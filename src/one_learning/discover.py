"""풀리지 않는 질문을 만나면 새 수를 만드는 탐구 과정.

각 단계는 세 가지를 확인한다.
1. 지금 가진 수로는 풀리지 않는 질문이 있는가 (새 수가 필요한 이유)
2. 새 수를 넣으면 그 질문이 풀리는가
3. 넓힌 뒤에도 예전 계산 결과와 계산 법칙이 그대로인가 (모순 검사)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from itertools import product
from .numbers import ONE, Diff, Frac, n_add, n_mul, show


@dataclass
class Step:
    name: str
    question: str
    unsolved: list[str]
    created: list[str]
    kept_old_results: bool
    broken_laws: list[str]
    accepted: bool
    note: str = ""
    extra: dict = field(default_factory=dict)


def naturals(limit: int) -> list[str]:
    """1을 되풀이해 이어 붙인다. limit은 실험을 멈추는 기준일 뿐이다."""
    out = [ONE]
    while len(out) < limit:
        out.append(n_add(out[-1], ONE))
    return out


def broken_laws(xs, add, mul) -> list[str]:
    """작은 수들로 계산 법칙이 깨지는 예를 찾는다. 증명이 아니라 반례 찾기다."""
    laws = {
        "덧셈 순서 바꾸기": lambda a, b, c: add(a, b) == add(b, a),
        "곱셈 순서 바꾸기": lambda a, b, c: mul(a, b) == mul(b, a),
        "덧셈 묶기": lambda a, b, c: add(add(a, b), c) == add(a, add(b, c)),
        "곱셈 묶기": lambda a, b, c: mul(mul(a, b), c) == mul(a, mul(b, c)),
        "나누어 곱하기": lambda a, b, c: mul(a, add(b, c)) == add(mul(a, b), mul(a, c)),
    }
    return [name for name, ok in laws.items()
            if not all(ok(a, b, c) for a, b, c in product(xs, repeat=3))]


def _keeps(xs, lift, old_add, old_mul, add, mul) -> bool:
    return all(lift(old_add(a, b)) == add(lift(a), lift(b)) and
               lift(old_mul(a, b)) == mul(lift(a), lift(b)) for a, b in product(xs, repeat=2))


def _unique(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def step_difference(ns) -> Step:
    """a + x = b 가 풀리지 않을 때 0과 음수를 만든다."""
    unsolved = [(a, b) for a, b in product(ns, repeat=2)
                if not any(n_add(a, x) == b for x in ns)]
    made = _unique(Diff(b, a) for a, b in unsolved)
    solved = all(Diff.of(a) + Diff(b, a) == Diff.of(b) for a, b in unsolved)
    add, mul = Diff.__add__, Diff.__mul__
    bad = broken_laws(made[:5], add, mul)
    keep = _keeps(ns, Diff.of, n_add, n_mul, add, mul)
    return Step("0과 음수", "a + x = b", [f"{show(a)} + x = {show(b)}" for a, b in unsolved],
                sorted({show(m) for m in made}, key=int, reverse=True), keep, bad, solved and keep and not bad)


def step_ratio(ns) -> Step:
    """a × x = b 가 풀리지 않을 때 분수를 만든다."""
    unsolved = [(a, b) for a, b in product(ns, repeat=2)
                if not any(n_mul(a, x) == b for x in ns)]
    made = _unique(Frac(Diff.of(b), Diff.of(a)) for a, b in unsolved)
    lift = lambda n: Frac.of(Diff.of(n))
    solved = all(lift(a) * Frac(Diff.of(b), Diff.of(a)) == lift(b) for a, b in unsolved)
    add, mul = Frac.__add__, Frac.__mul__
    bad = broken_laws(made[:4], add, mul)
    keep = _keeps(ns, lift, n_add, n_mul, add, mul)
    return Step("분수", "a × x = b", [f"{show(a)} × x = {show(b)}" for a, b in unsolved],
                [show(m) for m in made], keep, bad, solved and keep and not bad)


def step_divide_by_zero(ns) -> Step:
    """0 × x = 1 을 만족하는 수를 새로 정해 보고, 모순이 생기는지 본다."""
    zero, one = Diff(ONE, ONE), Diff.of(ONE)
    pool = _unique(Diff(a, b) for a, b in product(ns, repeat=2))
    always_zero = all((zero * x).is_zero for x in pool)
    # 0 + 0 = 0 이므로 나누어 곱하기가 지켜지면 1 = 0x = (0+0)x = 0x + 0x = 1 + 1 이 된다
    forced = (one, one + one)
    collapse = zero + zero == zero and forced[0] != forced[1]
    return Step("0으로 나누기", "0 × x = 1", ["0 × x = 1"], [], not collapse,
                ["나누어 곱하기"] if collapse else [], not collapse,
                f"받아들이면 {show(forced[0])} = {show(forced[1])}가 되어야 하므로 버린다.",
                {"0에 무엇을 곱해도 0": always_zero})


def step_square_root(ns, rounds: int = 5) -> Step:
    """x × x = 2 를 분수로 찾아보고, 점점 가까워지는 분수의 나열을 만든다."""
    two = n_add(ONE, ONE)
    hit = [(p, q) for p, q in product(naturals(40), repeat=2) if n_mul(p, p) == n_mul(two, n_mul(q, q))]
    p, q, trail = ONE, ONE, []
    for _ in range(rounds):  # p/q 다음은 (p+2q)/(p+q)
        gap = Diff(n_mul(p, p), n_mul(two, n_mul(q, q))).short()  # p² - 2q²
        trail.append({"분수": f"{show(p)}/{show(q)}", "p² - 2q²": show(gap)})
        p, q = n_add(p, n_mul(two, q)), n_add(p, q)
    return Step("제곱해서 2가 되는 수", "x × x = 2", ["x × x = 2"], [], True, [], False,
                "분자와 분모가 40 이하인 분수에는 답이 없다. 어떤 분수로도 안 된다는 증명은 docs/theory.md에 있다."
                if not hit else "답을 찾았다.", {"가까워지는 분수": trail})


def run(limit: int = 4) -> list[Step]:
    ns = naturals(limit)
    return [step_difference(ns), step_ratio(ns), step_divide_by_zero(ns), step_square_root(ns)]
