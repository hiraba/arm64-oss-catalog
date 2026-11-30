"""Set or check the Windows ARM64 process UTF-8 code page in Pandoc's manifest."""
import argparse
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
        write_resource(stage, manifest)
        if resource(stage) != manifest:
            raise ValueError("The serialized Win32 resource differs from the merged manifest")
        activation(stage, False)
        os.replace(stage, path)
    receipt = {"operation": "utf8-manifest", "input-sha256": original, "output-sha256": file_hash(path)}
    (path.parent / "post-link.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Embedded the UTF-8 application manifest in the Windows ARM64 executable")


if __name__ == "__main__":
    main()
