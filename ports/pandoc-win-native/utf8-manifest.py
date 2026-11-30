"""Set or check the Windows ARM64 process UTF-8 code page in Pandoc's manifest."""
import argparse
from dataclasses import dataclass
import ctypes
from ctypes import wintypes as w
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import tempfile
from xml.dom import minidom

ASM1 = "urn:schemas-microsoft-com:asm.v1"
ASM3 = "urn:schemas-microsoft-com:asm.v3"
WS2019 = "http://schemas.microsoft.com/SMI/2019/WindowsSettings"
RESOURCE = 24  # RT_MANIFEST
NAME = 1  # CREATEPROCESS_MANIFEST_RESOURCE_ID
LANG = 1033


def file_hash(path):
    h = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def api(kernel, name, result, args):
    function = getattr(kernel, name)
    function.restype = result
    function.argtypes = args
    return function


def wincheck(result):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


def resource(path):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = wincheck(api(kernel, "LoadLibraryExW", w.HMODULE, [w.LPCWSTR, w.HANDLE, w.DWORD])(
        str(path), None, 0x22))  # LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE
    try:
        res = wincheck(api(kernel, "FindResourceExW", w.HRSRC, [w.HMODULE, w.LPVOID, w.LPVOID, w.WORD])(
            handle, RESOURCE, NAME, LANG))
        size = wincheck(api(kernel, "SizeofResource", w.DWORD, [w.HMODULE, w.HRSRC])(handle, res))
        blob = wincheck(api(kernel, "LoadResource", w.HGLOBAL, [w.HMODULE, w.HRSRC])(handle, res))
        addr = wincheck(api(kernel, "LockResource", w.LPVOID, [w.HGLOBAL])(blob))
        return ctypes.string_at(addr, size)
    finally:
        wincheck(api(kernel, "FreeLibrary", w.BOOL, [w.HMODULE])(handle))


def write_resource(path, data):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    update = wincheck(api(kernel, "BeginUpdateResourceW", w.HANDLE, [w.LPCWSTR, w.BOOL])(str(path), False))
    finish = api(kernel, "EndUpdateResourceW", w.BOOL, [w.HANDLE, w.BOOL])
    try:
        buffer = ctypes.create_string_buffer(data)
        wincheck(api(kernel, "UpdateResourceW", w.BOOL, [w.HANDLE, w.LPVOID, w.LPVOID, w.WORD, w.LPVOID, w.DWORD])(
            update, RESOURCE, NAME, LANG, buffer, len(data)))
    except BaseException:
        finish(update, True)
        raise
    wincheck(finish(update, False))


@dataclass(frozen=True)
class ResourceSection:
    header: int
    directory: int
    rva: int
    raw_offset: int
    raw_size: int
    virtual_size: int
    directory_size: int


def resource_section(stream):
    """Locate the dedicated .rsrc section of the unsigned Pandoc PE32+ image."""
    stream.seek(60)
    pe, = struct.unpack("<I", stream.read(4))
    stream.seek(pe)
    if stream.read(6) != b"PE\0\0\x64\xaa":
        raise ValueError("Expected a native ARM64 PE")
    sections, = struct.unpack("<H", stream.read(2))
    stream.seek(pe + 20)
    optional_size, = struct.unpack("<H", stream.read(2))
    optional = pe + 24
    stream.seek(optional)
    header = stream.read(optional_size)
    if struct.unpack_from("<H", header)[0] != 0x20b or struct.unpack_from("<I", header, 108)[0] < 5:
        raise ValueError("Expected a PE32+ optional header with resource and security directories")
    if struct.unpack_from("<I", header, 64)[0] or any(struct.unpack_from("<II", header, 112 + 8 * 4)):
        raise ValueError("Expected an unsigned image with the linker's zero checksum")
    resource_field = 112 + 8 * 2
    directory_rva, directory_size = struct.unpack_from("<II", header, resource_field)
    for _ in range(sections):
        offset = stream.tell()
        section = stream.read(40)
        if section[:8] == b".rsrc\0\0\0":
            virtual_size, rva, raw_size, raw_offset = struct.unpack_from("<IIII", section, 8)
            if directory_rva != rva or not 0 < directory_size <= virtual_size <= raw_size:
                raise ValueError("Unexpected resource section layout")
            return ResourceSection(offset, optional + resource_field, rva, raw_offset,
                                   raw_size, virtual_size, directory_size)
    raise ValueError("Missing .rsrc section")


def copy_updated_resources(updated, target):
    # EndUpdateResourceW may discard bytes after the last mapped section,
    # including COFF symbols. Copy only its resource output to the original layout.
    with updated.open("rb") as source, target.open("r+b") as dest:
        old, new = resource_section(dest), resource_section(source)
        if old.rva != new.rva or old.raw_size != new.raw_size:
            raise ValueError("Updated resources must fit the original section at its original RVA")
        source.seek(new.raw_offset)
        payload = source.read(new.raw_size)
        if len(payload) != new.raw_size:
            raise ValueError("Truncated updated resource section")
        dest.seek(old.raw_offset)
        dest.write(payload)
        dest.seek(old.header + 8)
        dest.write(struct.pack("<I", new.virtual_size))
        dest.seek(old.directory + 4)
        dest.write(struct.pack("<I", new.directory_size))


def child(node, namespace, name, create=False):
    matches = [n for n in node.childNodes if n.namespaceURI == namespace and n.localName == name]
    if not matches and create:
        doc = node.ownerDocument
        element = doc.createElementNS(namespace, name)
        if node.namespaceURI != namespace:
            element.setAttribute("xmlns", namespace)
        node.appendChild(element)
        return element
    if len(matches) != 1:
        raise ValueError(f"Expected one {name} in {node.nodeName}, found {len(matches)}")
    return matches[0]


def activation(path, change):
    with path.open("rb") as stream:
        stream.seek(60)
        stream.seek(struct.unpack("<I", stream.read(4))[0])
        if stream.read(6) != b"PE\x00\x00\x64\xaa":
            raise ValueError("Expected a native ARM64 PE")
    doc = minidom.parseString(resource(path))
    root = doc.documentElement
    identity = child(root, ASM1, "assemblyIdentity")
    if change and identity.getAttribute("processorArchitecture").lower() == "x86":
        identity.setAttribute("processorArchitecture", "arm64")
    if identity.getAttribute("processorArchitecture").lower() not in ("arm64", "*"):
        raise ValueError("Unexpected assembly architecture")
    app = child(root, ASM3, "application", create=change)
    settings = child(app, ASM3, "windowsSettings", create=change)
    page = child(settings, WS2019, "activeCodePage", create=change)
    if change:
        if page.childNodes:
            raise ValueError("The input already specifies an active code page")
        page.appendChild(doc.createTextNode("UTF-8"))
        return doc.toxml(encoding="utf-8")
    if "".join(n.data for n in page.childNodes if n.nodeType == n.TEXT_NODE) != "UTF-8":
        raise ValueError("Expected UTF-8 in the embedded activeCodePage")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("apply", "check"))
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    path = args.executable.resolve(strict=True)
    if args.action == "check":
        activation(path, False)
        return
    original = file_hash(path)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        stage = Path(temp) / path.name
        shutil.copy2(path, stage)
        manifest = activation(stage, True)
        updated = Path(temp) / "updated-resources.exe"
        shutil.copy2(stage, updated)
        write_resource(updated, manifest)
        copy_updated_resources(updated, stage)
        if resource(stage) != manifest:
            raise ValueError("The serialized Win32 resource differs from the merged manifest")
        activation(stage, False)
        os.replace(stage, path)
    receipt = {"operation": "utf8-manifest", "input-sha256": original, "output-sha256": file_hash(path)}
    (path.parent / "post-link.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Embedded the UTF-8 application manifest in the Windows ARM64 executable")


if __name__ == "__main__":
    main()
