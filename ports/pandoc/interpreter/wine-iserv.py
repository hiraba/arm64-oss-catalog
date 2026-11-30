#!/usr/bin/env python3
"""Connect GHC's inherited host file descriptors to the target interpreter's stdio."""
import os
import sys

original = tuple(map(int, sys.argv[1:3]))
write_fd, read_fd = map(os.dup, original)
os.dup2(read_fd, 0)
os.dup2(write_fd, 1)
for fd in set(original + (read_fd, write_fd)) - {0, 1, 2}:
    os.close(fd)
os.execl(os.environ["PANDOC_WINE"], "wine", os.environ["PANDOC_TARGET_ISERV"])
