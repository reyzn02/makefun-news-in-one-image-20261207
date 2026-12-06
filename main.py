#!/usr/bin/env python3
"""THE MONDAY PAGE — Today's News in One Image, Monday 7 December 2026.

Writes the pre-rendered front page (entry.png, bundled beside this file)
to /output/entry.png and verifies it before finishing.

The page was rendered locally with Pillow from facts verified by web
search on 6-7 Dec 2026: 33 stories, 6 regions, 13 drawn scenes, 8 market
numbers. Every story on the page is dated with its real report date;
older events are labelled background. This program is stdlib-only and
does no network access: it only copies and verifies the bundled image.
"""

import hashlib
import os
import shutil
import sys

# SHA-256 of the bundled entry.png (rendered 7 Dec 2026, 1024x1024).
EXPECTED_SHA256 = "d882e69c99b38ef37ea7f5099343e2e2d1653349984afa3a7f5862a6886cfa55"
EXPECTED_BYTES = 232129
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576  # the gate: at most 1 MiB

SOURCE_NAME = "entry.png"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def source_path():
    """Path of the bundled image, next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def read_png_size(path):
    """Return (width, height) from a PNG header, stdlib only."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(path):
    """Check size, hash and dimensions of the bundled image."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError("image is %d bytes, over the 1 MiB gate" % size)
    if size != EXPECTED_BYTES:
        raise ValueError("image is %d bytes, expected %d"
                         % (size, EXPECTED_BYTES))
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256:
        raise ValueError("sha256 mismatch: got %s" % digest)
    width, height = read_png_size(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError("image is %dx%d, expected %dx%d"
                         % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return size, digest, width, height


def verify_copy(src, dst):
    """Confirm the copy is byte-identical to the verified source."""
    src_digest = sha256_file(src)
    dst_digest = sha256_file(dst)
    if src_digest != dst_digest:
        raise ValueError("copy digest %s != source digest %s"
                         % (dst_digest, src_digest))
    return dst_digest


def main():
    src = source_path()
    if not os.path.isfile(src):
        print("missing bundled image: %s" % src, file=sys.stderr)
        return 1
    size, digest, width, height = verify(src)
    if os.path.exists(OUTPUT_DIR) and not os.path.isdir(OUTPUT_DIR):
        print("output path %s is not a directory" % OUTPUT_DIR,
              file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    dst = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    if os.path.abspath(src) == os.path.abspath(dst):
        print("refusing to copy the image onto itself", file=sys.stderr)
        return 1
    shutil.copyfile(src, dst)
    verify_copy(src, dst)
    out_size, out_digest, out_w, out_h = verify(dst)
    if out_digest != digest or out_size != size:
        print("output verification failed", file=sys.stderr)
        return 1
    print("THE MONDAY PAGE — 7 Dec 2026")
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (dst, out_size, out_w, out_h, out_digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
