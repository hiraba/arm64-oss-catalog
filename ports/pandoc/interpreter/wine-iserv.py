#!/usr/bin/env python3
"""Connect GHC's inherited host file descriptors to the target interpreter's stdio."""
import os
import sys

write_fd, read_fd = (os.dup(int(fd)) for fd in sys.argv[1:3])
os.dup2(read_fd, 0)
os.dup2(write_fd, 1)
os.close(read_fd)
os.close(write_fd)
os.execl(os.environ["PANDOC_WINE"], "wine", os.environ["PANDOC_TARGET_ISERV"])
