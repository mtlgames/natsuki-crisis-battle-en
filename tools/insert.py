"""Put the typeset English (tools/textgfx.py) and its engine (asm/text.asm) into the ROM."""
import subprocess
import tempfile
from pathlib import Path

import repack
import textdump
import textgfx

ASM = textdump.ROOT / "asm"
ASAR = textdump.ROOT / "tools" / "asar" / "asar.exe"
FREE = [(0x263AA0, 0x270000), (0x270000, 0x280000), (0x220D44, 0x230000)]  # runs of FF at bank ends; one range = one bank
TABLES = {name: (at, count, width) for name, _, at, count, width in textdump.TABLES}


def storage(rom, out):
    """store(data): puts data into the free space of out, returns its CPU address."""
    free = [list(r) for r in FREE]

    def store(data):
        """CPU address of data in free space, inside one bank."""
        for r in free:
            if r[0] + len(data) <= r[1]:
                at, r[0] = r[0], r[0] + len(data)
                assert rom[at:r[0]] == b"\xff" * len(data), f"{at:06X} is not free"
                out[at:r[0]] = data
                return 0xC00000 | at
        raise ValueError("free space is full")

    return store


def text(rom, out, store, override=None):
    """Replace every string of script/ in out; override = {id: text} for test lines."""
    limit, ranges = textgfx.limits(), repack.text_ranges(rom)
    for start, end in ranges.values():  # nothing reads the Japanese any more
        out[start:end] = b"\xff" * (end - start)
    header_at, header_end = ranges["battle"]
    for _, name, slots, _, line in textgfx.texts(override):
        if name == "battle":  # 16-bit pointers: the header stays in bank $C3, where the Japanese was
            header, data = textgfx.record8(line, limit[name])
            header += store(data).to_bytes(3, "little")
            assert header_at + len(header) <= header_end
            out[header_at:header_at + len(header)] = header
            at, header_at = header_at, header_at + len(header)
        else:
            at = store(textgfx.record16(name, line, limit[name]))
        table, _, width = TABLES[name]
        for i in slots:
            out[table + i * width:table + (i + 1) * width] = at.to_bytes(3, "little")[:width]


def addresses(rom):
    """{id: CPU address of a byte the engine reads only to show that string} in a built ROM, from the pointer tables.

    The record's first byte; the second of a battle header, because the engine's 16-bit read of a header's last byte also touches the next header."""
    out = {}
    for id_, name, slots, *_ in textgfx.texts():
        table, _, width = TABLES[name]
        at = int.from_bytes(rom[table + slots[0] * width:table + (slots[0] + 1) * width], "little")
        out[id_] = at if width == 3 else (0xC30000 | at) + 1  # 16-bit pointers: battle, bank $C3
    return out


def assemble(rom, source, defines):
    """rom with asm/<source> applied; defines = {name: number}."""
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "rom.sfc"
        path.write_bytes(rom)
        r = subprocess.run([ASAR, "--fix-checksum=off", *(f"-D{k}=${v:X}" for k, v in defines.items()), ASM / source, path], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"asar failed:\n{r.stdout}{r.stderr}")
        return path.read_bytes()
