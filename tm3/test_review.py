import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

import review


class ReviewTest(unittest.TestCase):
    def entry(self, original, translation, **extra):
        row = dict(id='DATA5.BIN#8', source_sha256=hashlib.sha256(original.encode()).hexdigest(),
                   translation=translation, **extra)
        return review.check(row, original)

    def test_does_not_count_name_as_literal(self):
        self.assertEqual(self.entry('です。', '{name} here.', page='2'), (6, 6))
        with self.assertRaisesRegex(ValueError, 'missing name'):
            self.entry('です。', 'here.', page='2')

    def test_rejects_broken_text(self):
        for src, en in [('あ', 'abc'), ('%sです%c', '%c hi%s'),
                        ('あ_', 'hi'), ('あ\nい', 'a b'), ('あ', '私'), ('あ', '\0')]:
            with self.subTest(en=en), self.assertRaises(ValueError):
                self.entry(src, en)

    def test_game_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rows = [{'id': 'DATA5.BIN#8', 'original': 'あ\nい'},
                    {'id': 'SLPM_650.80#1', 'original': '試験'}]
            data = root/'DATA5.BIN'
            data.write_bytes(b'12345678' + 'あ\rい'.encode('cp932'))
            (root/'SLPM_650.80').write_bytes(b'0' + '試験'.encode('cp932'))
            review.verify_game(rows, root)
            if importlib.util.find_spec('pycdlib'):
                import pycdlib
                image = pycdlib.PyCdlib()
                image.new()
                for path in root.iterdir():
                    image.add_file(str(path), iso_path='/'+path.name+';1')
                iso = root/'test.iso'
                image.write(str(iso))
                image.close()
                review.verify_game(rows, iso)
            data.write_bytes(b'12345678')
            with self.assertRaisesRegex(ValueError, 'DATA5.BIN#8'):
                review.verify_game(rows, root)


if __name__ == '__main__':
    unittest.main()
