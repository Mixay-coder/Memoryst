import tempfile
from pathlib import Path
import unittest
from memoryst import check, example


class ImportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        example(folder)
        self.wav = folder / '0042.wav'
        self.csv = folder / '0042.csv'

    def test_example(self):
        self.assertEqual(check(self.wav), ([(12500, 7500), (43000, 38000)], []))

    def test_rows(self):
        self.csv.write_text('record_id,time_ms\n0042,350\n0043,10\n0042,45000\n0042,-1\n')
        marks, errors = check(self.wav)
        self.assertEqual(marks, [(350, 0)])
        self.assertEqual(len(errors), 3)

    def test_missing(self):
        self.csv.unlink()
        self.assertTrue(check(self.wav)[1])

    def test_truncated(self):
        self.wav.write_bytes(self.wav.read_bytes()[:-100])
        with self.assertRaises(ValueError):
            check(self.wav)
