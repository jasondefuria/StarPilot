#!/usr/bin/env python3
"""Inspect metadata and the container checksum of a local Honda Z-format RWD."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def inspect_rwd(data: bytes) -> dict:
  if not data.startswith(b"Z\r\n"):
    raise ValueError("expected a Z-format RWD header")

  body = memoryview(data)[:-4]
  offset = 3

  def read(length):
    nonlocal offset
    end = offset + length
    if end > len(body):
      raise ValueError("truncated RWD header")
    value = body[offset:end]
    offset = end
    return value

  identifiers = []
  for index in range(6):
    count = read(1)[0]
    for _ in range(count):
      value = read(read(1)[0])
      if index == 3:
        identifiers.append(bytes(value).rstrip(b"\0").decode("ascii", errors="replace"))

  start, length = struct.unpack(">II", read(8))
  if length == 0 or length != len(body) - offset:
    raise ValueError("declared payload length does not match the file")

  stored = int.from_bytes(data[-4:], "little")
  calculated = sum(body) & 0xffffffff
  return {
    "format": "Z",
    "size_bytes": len(data),
    "sha256": hashlib.sha256(data).hexdigest(),
    "header_firmware_ids": identifiers,
    "payload_start": f"0x{start:X}",
    "payload_size_bytes": length,
    "container_checksum": {
      "stored": f"0x{stored:08X}",
      "calculated": f"0x{calculated:08X}",
      "matches": stored == calculated,
    },
  }


def main() -> int:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("file", type=Path)
  args = parser.parse_args()
  try:
    result = inspect_rwd(args.file.read_bytes())
  except (OSError, ValueError) as exc:
    parser.exit(1, f"{args.file}: {exc}\n")
  print(json.dumps(result, indent=2))
  return 0 if result["container_checksum"]["matches"] else 1


if __name__ == "__main__":
  raise SystemExit(main())
