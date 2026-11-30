/* Windows Unicode entry point and path handling. GPL-2.0-or-later. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

int imgdataopt_main(int argc, char **argv);

FILE *imgdataopt_fopen(const char *path, const char *mode) {
  int count = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, NULL, 0);
  wchar_t *wide;
  FILE *file = NULL;
  if (!count) return NULL;
  wide = calloc((size_t)count, sizeof(*wide));
  if (!wide) return NULL;
  if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, wide, count))
    file = _wfopen(wide, mode[0] == 'r' ? L"rb" : L"wb");
  free(wide);
  return file;
}

int wmain(int argc, wchar_t **wide) {
  int i, result = 120;
  char **argv = calloc((size_t)argc + 1, sizeof(*argv));
  if (argv) {
    for (i = 0; i < argc; ++i) {
      int bytes = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, wide[i], -1, NULL, 0, NULL, NULL);
      if (!bytes || !(argv[i] = malloc((size_t)bytes))) break;
      if (!WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, wide[i], -1, argv[i], bytes, NULL, NULL)) break;
    }
    if (i == argc) result = imgdataopt_main(argc, argv);
    for (i = 0; i < argc; ++i) free(argv[i]);
    free(argv);
  }
  return result;
}
