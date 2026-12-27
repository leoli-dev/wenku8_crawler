#!/usr/bin/env python3
"""將繁體中文正文轉為簡體中文。

偵測策略與 czbooks-downloader 相同：
用 OpenCC 的 tw2s（台灣繁體 → 大陸簡體）試轉一次，統計「字形有變的漢字比例」；
超過 TRADITIONAL_THRESHOLD 視為繁體，輸出轉換結果，否則原樣保留。
opencc 未安裝時直接原樣輸出，不影響下載流程。
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

try:
    from opencc import OpenCC  # 繁體→簡體轉換（opencc-python-reimplemented）
except ImportError:  # pragma: no cover
    OpenCC = None

# 繁體/簡體判定閾值：每章「會被 tw2s 轉換的漢字比例」超過此值即視為繁體。
# 實測：繁體章節約 28-32% 漢字會變，純簡體約 0%，用 5% 作分界安全。
TRADITIONAL_THRESHOLD = 0.05

_converter_cache: dict[str, Any] = {}


def _get_converter(config: str = "tw2s") -> Any:
    """取得（並快取）OpenCC 轉換器。tw2s = 台灣繁體 → 大陸簡體。"""
    if OpenCC is None:
        raise RuntimeError("opencc 未安裝，無法轉換繁體中文")
    if config not in _converter_cache:
        _converter_cache[config] = OpenCC(config)
    return _converter_cache[config]


def to_simplified(content: str) -> str:
    """偵測內容是否為繁體中文；是就轉簡體，不是就原封不動。"""
    if OpenCC is None or not content:
        return content
    converted = _get_converter().convert(content)
    total = sum(1 for c in content if "\u4e00" <= c <= "\u9fff")
    if total == 0:
        return content
    changed = sum(1 for a, b in zip(content, converted) if a != b)
    if changed / total > TRADITIONAL_THRESHOLD:
        return converted
    return content


def main() -> None:
    # 用法：to_simplified.py [input.txt] < stdin > stdout
    if len(sys.argv) > 2:
        print("用法: to_simplified.py [input.txt]", file=sys.stderr)
        sys.exit(1)
    if len(sys.argv) == 2:
        content = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        content = sys.stdin.buffer.read().decode("utf-8")
    converted = to_simplified(content)
    sys.stdout.write(converted)
    if converted != content:
        print("        已转简体", file=sys.stderr)


if __name__ == "__main__":
    main()
