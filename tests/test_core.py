"""杀青算子行为测试。"""

import unittest
from shaqing.core import ShaqingManuscript, ShaqingError


class TestShaqing(unittest.TestCase):
    def setUp(self):
        self.m = ShaqingManuscript()
        self.m.draft("初稿")

    def test_edit_before_finalize(self):
        self.m.edit("二稿")
        self.assertEqual(self.m.version()["content"], "二稿")
        self.assertFalse(self.m.version()["finalized"])

    def test_finalize_freezes(self):
        self.m.finalize()
        with self.assertRaisesRegex(ShaqingError, "不可改"):
            self.m.edit("改定本")
        self.assertEqual(self.m.version()["content"], "初稿")

    def test_double_finalize_rejected(self):
        self.m.finalize()
        with self.assertRaisesRegex(ShaqingError, "已杀青"):
            self.m.finalize()

    def test_new_version_after_finalize(self):
        self.m.finalize()
        v = self.m.new_version("修订版")
        self.assertEqual(v, 1)
        self.assertEqual(self.m.version()["content"], "修订版")
        self.assertFalse(self.m.version()["finalized"])

    def test_new_version_before_finalize_rejected(self):
        with self.assertRaisesRegex(ShaqingError, "尚未杀青"):
            self.m.new_version("抢跑")

    def test_empty_content_rejected(self):
        with self.assertRaises(ShaqingError):
            self.m.edit("  ")


if __name__ == "__main__":
    unittest.main()
