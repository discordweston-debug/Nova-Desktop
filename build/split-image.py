import hashlib
import sys
from pathlib import Path

source = Path(sys.argv[1])
destination = Path(sys.argv[2])
destination.mkdir(parents=True, exist_ok=True)
digest = hashlib.sha256()
part_size = 1_200_000_000
with source.open("rb") as original:
    part = 0
    while original.tell() < source.stat().st_size:
        part += 1
        with (destination / (source.name + ".part" + str(part))).open("xb") as output:
            remaining = part_size
            while remaining:
                chunk = original.read(min(8 * 1024 * 1024, remaining))
                if not chunk:
                    break
                output.write(chunk)
                digest.update(chunk)
                remaining -= len(chunk)
(destination / (source.stem + ".sha256.txt")).write_text(
    digest.hexdigest() + "  " + source.name + "\n", encoding="utf-8")
