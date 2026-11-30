// Windows console entry point for the Win32 frontend's Unicode file I/O.
#include "flips.h"

int wmain(int argc, wchar_t **argv)
{
    if (argc == 1) usage();
    return flipsmain(argc, argv);
}
