#!/usr/bin/env bash
# Run in MSYS2 CLANGARM64, after the native executables are built.
set -euo pipefail
out=${1:?package}
mkdir -p "$out/licenses/msys2"
while IFS= read -r -d '' exe; do
  while IFS= read -r dll; do
    cp -n "$dll" "$(dirname "$exe")/"
    owner=$(pacman -Qqo "$dll")
    pacman -Q "$owner" >> "$out/licenses/msys2/packages.txt"
    # Some split packages install upstream notices under the base package name.
    while IFS= read -r path; do
      if [[ -f "$path" ]]; then
        dest="$out/licenses/msys2/${path#*/share/licenses/}"
        mkdir -p "$(dirname "$dest")"
        cp "$path" "$dest"
      fi
    done < <(pacman -Qlq "$owner" | grep '/share/licenses/' || :)
  done < <(
    ldd "$exe" | awk '/=> \/clangarm64\// {print $3}'
    if [[ $(basename "$exe") == binjgb.exe ]]; then
      # sdl2-compat loads this DLL at run time, so it is absent from the PE import table.
      echo "$MINGW_PREFIX/bin/SDL3.dll"
      ldd "$MINGW_PREFIX/bin/SDL3.dll" | awk '/=> \/clangarm64\// {print $3}'
    fi
  )
done < <(find "$out" -name '*.exe' -print0)
if [[ -f "$out/licenses/msys2/packages.txt" ]]; then
  sort -u "$out/licenses/msys2/packages.txt" -o "$out/licenses/msys2/packages.txt"
  # Pick up documentation owned by another output of a split source package.
  cp -R "$MINGW_PREFIX/share/licenses/." "$out/licenses/msys2/"
fi
