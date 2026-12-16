"""Static PT_LOAD alignment screen for the Debian ARM64 desktop VM."""
import struct
from pathlib import Path

PAGE = 16384
HEADER = struct.Struct('<16sHHIQQQIHHHHHH')
PROGRAM = struct.Struct('<IIQQQQQQ')


def scan(stream):
    header = stream.read(HEADER.size)
    if not header.startswith(b'\x7fELF\x02\x01'):
        return None
    _, kind, machine, _, _, offset, _, _, _, size, count, *_ = HEADER.unpack(header)
    if machine != 183 or kind not in (2, 3):
        return None
    if size != PROGRAM.size or not count:
        raise ValueError('unexpected program header table')
    stream.seek(offset)
    loads = 0
    for _ in range(count):
        typ, _, pos, va, _, _, mem, align = PROGRAM.unpack(stream.read(size))
        if typ == 1 and mem:
            loads += 1
            if (va - pos) % PAGE or align < PAGE:
                return False
    if not loads:
        raise ValueError('no load segments')
    return True


def main():
    checked = 0
    flagged = []
    for root in ('/usr/bin', '/usr/lib/aarch64-linux-gnu', '/usr/libexec'):
        for path in Path(root).rglob('*'):
            if path.is_symlink() or not path.is_file():
                continue
            with path.open('rb') as stream:
                result = scan(stream)
            if result is not None:
                checked += 1
                if not result:
                    flagged.append(str(path))
    print('LAB_ELF_16K checked=%d flagged=%d' % (checked, len(flagged)))
    for path in sorted(flagged):
        print('LAB_ELF_REVIEW', path)
    if not checked:
        raise SystemExit('no ARM64 binaries scanned')


if __name__ == '__main__':
    main()
