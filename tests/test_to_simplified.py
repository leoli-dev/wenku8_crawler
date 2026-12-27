import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import to_simplified as conv  # noqa: E402


class ToSimplifiedTests(unittest.TestCase):
    def test_traditional_is_converted(self):
        text = "這是一個繁體中文的章節測試，裡面的字詞都會被轉換成簡體字。"
        result = conv.to_simplified(text)
        self.assertNotEqual(result, text)
        self.assertIn("简体", result)

    def test_simplified_is_unchanged(self):
        text = "这是一个简体中文的章节测试，里面的字词都会保持原样不变。"
        self.assertEqual(conv.to_simplified(text), text)

    def test_low_ratio_traditional_preserved(self):
        # 30+ 個簡體漢字中只混入 1 個繁體字，比例低於 5% 門檻，原樣保留。
        text = "他走到山坡上面，看着远处的山峰与云彩，心情渐渐平静下来，觉得今天天气真好，于是決定慢慢走回家去。"
        self.assertEqual(conv.to_simplified(text), text)

    def test_empty_and_ascii_safe(self):
        self.assertEqual(conv.to_simplified(""), "")
        self.assertEqual(conv.to_simplified("Chapter 12\n---\n"), "Chapter 12\n---\n")

    def test_missing_opencc_falls_back(self):
        original = conv.OpenCC
        try:
            conv.OpenCC = None
            text = "這是一個繁體中文的章節測試。"
            self.assertEqual(conv.to_simplified(text), text)
        finally:
            conv.OpenCC = original


if __name__ == "__main__":
    unittest.main()
