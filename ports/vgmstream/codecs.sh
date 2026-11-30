# Build both incompatible CELT ABIs with the symbol namespaces used by vgmstream.
# Called from the staged vgmstream source directory by build.sh.
celt_root="$work/celt"
mkdir -p "$celt_root"
for version in 0.6.1 0.11.0; do
  case "$version" in
    0.6.1) id=0061; digest=a991dff4a9e0772ede0881d81cdc7ac559148c2194885cbdd534fe4af43779da; library=libcelt.a ;;
    0.11.0) id=0110; digest=c94d4d34f5a2caa1574b1a94869202cacd959b55f643a8bafe0660008acad9c3; library=libcelt0.a ;;
  esac
  archive="$celt_root/celt-$version.tar.gz"
  if [[ -n ${CELT_ARCHIVES:-} ]]; then cp "$CELT_ARCHIVES/celt-$version.tar.gz" "$archive"
  else curl -fLsS --retry 3 "https://downloads.xiph.org/releases/celt/celt-$version.tar.gz" -o "$archive"; fi
  echo "$digest  $archive" | shasum -a 256 -c -
  tar xf "$archive" -C "$celt_root"
  dir="$celt_root/celt-$version"
  cp cmake/autoconf/config.{guess,sub} "$dir/"
  extra=(--disable-shared --enable-static --disable-oggtest)
  if [[ -n "$suffix" ]]; then extra+=(--host=aarch64-w64-mingw32); fi
  if [[ $id == 0110 ]]; then
    cp ext_libs/extra/celt-0110/ecintrin.h "$dir/libcelt/"
    extra+=(--enable-custom-modes)
  fi
  flags="-O2"
  for symbol in $(sed -n '/set(CELT_CFLAGS/,/^[[:space:]]*)/p' cmake/dependencies/celt.cmake | sed '1d;$d'); do
    flags="$flags -D$symbol=${symbol}_$id"
  done
  (cd "$dir" && CFLAGS="$flags" ./configure "${extra[@]}" && make -C libcelt -j4)
  cp "$dir/libcelt/.libs/$library" "$celt_root/$id.a"
  cp "$dir/COPYING" "$out/CELT-$version-COPYING"
done
# Build upstream's CLI against libraries from the chosen ARM64 package prefix.
# The upstream Windows import stubs refer to Intel DLLs.
cat >> src/CMakeLists.txt <<'CMAKE'

find_package(PkgConfig REQUIRED)
pkg_check_modules(CODECS REQUIRED IMPORTED_TARGET libmpg123 vorbisfile vorbis ogg speex libavcodec libavformat libavutil libswresample)
target_compile_definitions(libvgmstream PRIVATE VGM_USE_MPEG VGM_USE_VORBIS VGM_USE_SPEEX VGM_USE_CELT VGM_USE_FFMPEG)
target_link_libraries(libvgmstream PRIVATE PkgConfig::CODECS "${CELT_ROOT}/0061.a" "${CELT_ROOT}/0110.a")
CMAKE
