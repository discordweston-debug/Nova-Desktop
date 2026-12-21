import os
import sys

with open(sys.argv[1], "r+b") as image:
    def read_at(offset, size):
        image.seek(offset)
        data = image.read(size)
        if len(data) != size:
            raise ValueError("Short image")
        return data
    pvd = read_at(32768, 2048)
    gpt = read_at(512, 512)
    if pvd[1:6] != b"CD001" or gpt[:8] != b"EFI PART":
        raise ValueError("Invalid hybrid image")
    size = int.from_bytes(pvd[80:84], "little") * 2048
    alternate = int.from_bytes(gpt[32:40], "little")
    if alternate * 512 + 512 != size or read_at(alternate * 512, 8) != b"EFI PART":
        raise ValueError("Backup GPT does not match volume size")
    image.seek(size)
    while chunk := image.read(1024 * 1024):
        if any(chunk):
            raise ValueError("Unexpected data after backup GPT")
    image.truncate(size)
