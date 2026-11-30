#!/usr/bin/env bash
# Collect private DLLs from the same MSYS2 CLANGARM64 prefix as the linker.
set -euo pipefail
out=${1:?package}
mkdir -p "$out/licenses/msys2"
declare -A scanned=()
queue=()
while IFS= read -r -d '' exe; do queue+=("$exe"); done < <(find "$out" -iname '*.exe' -print0)
for ((index=0; index<${#queue[@]}; index++)); do
  binary=${queue[index]}
  key=${binary,,}
  if [[ -v scanned[$key] ]]; then continue; fi
  scanned[$key]=1
  directory=$(dirname "$binary")
  imports=$(llvm-objdump -p "$binary" | awk '/DLL Name:/ {gsub(/\r/, "", $3); print $3}')
  # SDL2's compatibility shim calls LoadLibraryA; SDL3 is absent from its import table.
  if [[ ${binary##*/} == binjgb.exe ]]; then
    test -f "$MINGW_PREFIX/bin/SDL3.dll"
    imports+=$'\nSDL3.dll'
  fi
  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    dll="$MINGW_PREFIX/bin/$name"
    [[ -f "$dll" ]] || continue  # Windows supplies the system DLLs.
    if [[ ! -f "$directory/$name" ]]; then cp "$dll" "$directory/$name"; fi
    queue+=("$directory/$name")
    owner=$(pacman -Qqo "$dll")
    pacman -Q "$owner" >> "$out/licenses/msys2/packages.txt"
  done <<< "$imports"
done
if [[ -f "$out/licenses/msys2/packages.txt" ]]; then
  sort -u "$out/licenses/msys2/packages.txt" -o "$out/licenses/msys2/packages.txt"
  # Split-package notices can belong to another output of the same source package.
  cp -R "$MINGW_PREFIX/share/licenses/." "$out/licenses/msys2/"
fi
if [[ -f "$out/bin/binjgb.exe" ]]; then
  ls -l "$out/bin/"*.dll
  test -s "$out/bin/SDL3.dll"
fi
