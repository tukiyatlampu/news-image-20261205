#!/usr/bin/env python3
"""news-image-20261205 entrypoint (stdlib only).

Copies the committed entry.png to $MAKEFUN_OUTPUT_DIR/entry.png.
The grader runs with no network and reads the output as a different user,
so the copy is made world-readable (mode 0644) BEFORE the atomic rename.
Validates the PNG signature and the 1 MiB cap; writes atomically via a
temp file in the output directory so the two grader runs are byte-identical.
"""

import hashlib
import os
import sys
import tempfile

MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        sys.stderr.write("MAKEFUN_OUTPUT_DIR is not set\n")
        return 2
    with open(src, "rb") as fh:
        data = fh.read()
    if data[:8] != PNG_MAGIC:
        sys.stderr.write("entry.png is not a PNG\n")
        return 1
    if len(data) > MAX_BYTES:
        sys.stderr.write("entry.png is %d bytes, over 1 MiB\n" % len(data))
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        # The grader reads the output as a different user: mkstemp makes
        # mode 0600, so widen to world-readable BEFORE the atomic rename.
        os.chmod(tmp, 0o644)
        os.replace(tmp, dst)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    sys.stdout.write(
        "wrote %s (%d bytes, sha256 %s)\n"
        % (dst, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
