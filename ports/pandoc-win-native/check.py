"""Exercise conversion and both in-process and external filters with a native Pandoc."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from build import pe_arm


def main():
    pandoc, clang = [Path(arg).resolve(strict=True) for arg in sys.argv[1:]]
    pe_arm(pandoc)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        def call(*args):
            return subprocess.check_output([pandoc, *args], cwd=work, text=True, encoding="utf-8")
        (work / "原稿.md").write_text("# 日本語\n\nfirst\n", encoding="utf-8")
        call("原稿.md", "-o", "資料.docx")
        assert "word/document.xml" in ZipFile(work / "資料.docx").namelist()
        assert "日本語" in call("資料.docx", "-t", "markdown")
        (work / "replace.lua").write_text('function Str(s) if s.text == "first" then return pandoc.Str("luaok") end end')
        # A small native filter replaces a token in Pandoc's JSON stream, preserving all other bytes.
        (work / "filter.c").write_text("""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    char doc[65536]; size_t n=fread(doc,1,sizeof(doc)-1,stdin); doc[n]=0;
    char *word=strstr(doc,"\"luaok\""); if(!word) return 1;
    memcpy(word+1,"extok",5); return fwrite(doc,1,n,stdout)==n?0:2;
}""".replace('""luaok""', '"\\"luaok\\""'))
        subprocess.run([clang, "-O2", "-o", "filter.exe", "filter.c"], cwd=work, check=True)
        pe_arm(work / "filter.exe")
        doc = json.loads(call("原稿.md", "--lua-filter", "replace.lua", "--filter", str(work / "filter.exe"), "-t", "json"))
        assert doc["blocks"][1]["c"] == [{"t":"Str", "c":"extok"}], doc
        print("Verified native ARM64 PE, Japanese Markdown/DOCX, Lua and external JSON filters")


if __name__ == "__main__":
    main()
