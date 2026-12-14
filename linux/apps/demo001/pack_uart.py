#!/usr/bin/env python3
"""Create numbered APP-001B-style UART commands and their checksum manifest."""
import argparse
import base64
import hashlib
from pathlib import Path


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()

    data = args.executable.read_bytes()
    if args.executable.name != "demo001" or not data.startswith(b"\x7fELF"):
        parser.error("expected the built demo001 ELF")
    encoded = base64.b64encode(data).decode("ascii")
    pieces = [encoded[i:i + 384] for i in range(0, len(encoded), 384)]
    if len(pieces) > 10000:
        parser.error("package exceeds four-digit chunk numbering")
    commands = "".join(
        f"printf '%s' '{piece}' > \"$d/{index:04d}\"\n"
        for index, piece in enumerate(pieces)
    ).encode("ascii")
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "uart-chunks.txt").write_bytes(commands)
    (args.out / "SHA256SUMS.txt").write_bytes(
        f"{checksum(data)}  demo001\n"
        f"{checksum(commands)}  uart-chunks.txt\n".encode("ascii")
    )
    print(f"{len(data)} ELF bytes, {len(encoded)} Base64 characters, {len(pieces)} chunks")


if __name__ == "__main__":
    main()
