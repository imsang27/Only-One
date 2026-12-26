"""기준 실험을 돌리고 결과를 출력한다. --save를 붙이면 data/baseline.json에 저장한다."""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from one_learning.discover import run  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=4, help="1부터 몇까지 만들고 시작할지 (기본 4)")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    if not 2 <= a.limit <= 8:
        ap.error("--limit은 2부터 8까지 쓸 수 있습니다.")
    steps = run(a.limit)
    for s in steps:
        print(f"\n[{s.name}]  질문: {s.question}")
        print("  풀리지 않은 예:", ", ".join(s.unsolved[:4]), f"(모두 {len(s.unsolved)}개)")
        if s.created:
            print("  새로 만든 수:", ", ".join(s.created))
        print("  판정:", "받아들임" if s.accepted else "보류하거나 버림", "| 예전 결과 유지:", "예" if s.kept_old_results else "아니요",
              "| 깨진 법칙:", ", ".join(s.broken_laws) or "없음")
        if s.note:
            print("  메모:", s.note)
        for t in s.extra.get("가까워지는 분수", []):
            print("   ", t["분수"], " p² - 2q² =", t["p² - 2q²"])
    if a.save:
        out = ROOT / "data" / "baseline.json"
        out.write_text(json.dumps([asdict(s) for s in steps], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("\n저장:", out)


if __name__ == "__main__":
    main()
