"""读 splits/testset.yaml：训练评测隔离清单（CV2、CV3 共用）。只依赖 PyYAML。

    from testset import load, is_test, vols
    ts = load()                              # 缺省读本仓 splits/testset.yaml
    is_test(ts, "988g3f0wsu", "42")          # 整册
    is_test(ts, "99k3i35yww", "1", page=5)   # 按页（条目写 pages: [页号…]）
    vols(ts, "988g3f0wsu", "dev")            # ['20', '30']

册号按数值比（"042"＝"42"），不按字符串。命令行：python scripts/testset.py <书id> [册[:页]]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUT_BENCH = {"988g3f0wsu": "shiji", "995ejelvk0": "qtw", "96mid1ogzk": "dianben", "99k3i35yww": "maijing",
             "988g89tszv": "hanshu", "98y6h42f41": "mbj"}


def _v(v) -> str:
    s = str(v)
    return str(int(s)) if s.isdigit() else s


def load(path: str | Path | None = None) -> dict:
    import yaml
    p = Path(path) if path else ROOT / "splits" / "testset.yaml"
    d = yaml.safe_load(p.read_text(encoding="utf-8"))
    d["_root"] = str(p.resolve().parent.parent)
    return d


def _entries(ts: dict, book: str, which: str) -> list[dict]:
    return list(((ts.get("books") or {}).get(book) or {}).get(which) or [])


def _hit(ts: dict, book: str, e: dict, vol, page) -> bool:
    if _v(e["vol"]) != _v(vol):
        return False
    pages = e.get("pages")
    if pages is None:
        return True                       # 整册
    if page is None:
        return False                      # 条目按页，问的是整册：不算整册留出
    return int(page) in {int(p) for p in pages}


def is_test(ts: dict, book: str, vol, page=None) -> bool:
    return any(_hit(ts, book, e, vol, page) for e in _entries(ts, book, "test"))


def split_of(ts: dict, book: str, vol, page=None) -> str:
    if is_test(ts, book, vol, page):
        return "test"
    if any(_hit(ts, book, e, vol, page) for e in _entries(ts, book, "dev")):
        return "dev"
    return "train"


def vols(ts: dict, book: str, which: str, whole_only: bool = True) -> list[str]:
    """某集的册。whole_only：只要整册条目（按页的条目不算）。"""
    return [str(e["vol"]) for e in _entries(ts, book, which) if not whole_only or e.get("pages") is None]


def test_pages(ts: dict, book: str) -> dict[str, set[int]]:
    """按页留出的条目：{册: 页集}。"""
    out: dict[str, set[int]] = {}
    for e in _entries(ts, book, "test"):
        p = e.get("pages")
        if p is None:
            continue
        out.setdefault(str(e["vol"]), set()).update(int(x) for x in p)
    return out


if __name__ == "__main__":
    ts = load()
    if len(sys.argv) < 2:
        for b in ts["books"]:
            print(b, "test", vols(ts, b, "test", False), "dev", vols(ts, b, "dev", False))
    else:
        b = sys.argv[1]
        if len(sys.argv) > 2:
            v, _, p = sys.argv[2].partition(":")
            print(split_of(ts, b, v, int(p) if p else None))
        else:
            print("test", vols(ts, b, "test", False), {k: sorted(v) for k, v in test_pages(ts, b).items()}, "dev", vols(ts, b, "dev", False))
