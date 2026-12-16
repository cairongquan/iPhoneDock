import io
import unittest
from elf_pages import HEADER, PROGRAM, PAGE, scan


def sample(address, align=PAGE, machine=183):
    ident = b'\x7fELF\x02\x01'
    header = HEADER.pack(ident, 3, machine, 1, 0, HEADER.size, 0, 0,
                         HEADER.size, PROGRAM.size, 2, 0, 0, 0)
    segments = [PROGRAM.pack(1, 5, pos, va, 0, 256, 256, align)
                for pos, va in [(0, 0), (4096, address)]]
    return io.BytesIO(header + b''.join(segments))


class Alignment(unittest.TestCase):
    def test_matching_offset(self):
        self.assertTrue(scan(sample(PAGE + 4096)))

    def test_mismatch_in_second_segment(self):
        self.assertFalse(scan(sample(PAGE)))

    def test_small_alignment(self):
        self.assertFalse(scan(sample(PAGE + 4096, 4096)))

    def test_skip_unrelated(self):
        self.assertIsNone(scan(sample(PAGE, machine=62)))
        self.assertIsNone(scan(io.BytesIO(b'#!/bin/bash')))


if __name__ == '__main__':
    unittest.main()
