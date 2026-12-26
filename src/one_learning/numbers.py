"""막대 하나("1")와 이어 붙이기만으로 만든 수.

파이썬의 정수 계산은 쓰지 않는다. 자연수는 "1"을 이어 붙인 문자열이고,
나머지 수는 이미 만든 수의 쌍이다. 0이 없는 상태에서 출발하므로
뺄셈의 수도 1 이상의 자연수 두 개로 나타낸다.
"""
from __future__ import annotations
from dataclasses import dataclass

ONE = "1"


def n_add(a: str, b: str) -> str:
    """두 막대 묶음을 이어 붙인다."""
    return a + b


def n_mul(a: str, b: str) -> str:
    """b의 막대마다 a를 한 번씩 이어 붙인다."""
    out = ""
    for _ in b:
        out = n_add(out, a) if out else a
    return out


def n_pow(a: str, b: str) -> str:
    """b의 막대마다 a를 한 번씩 곱한다."""
    out = ""
    for _ in b:
        out = n_mul(out, a) if out else a
    return out


@dataclass(frozen=True, eq=False)
class Diff:
    """'down에 무엇을 더하면 up이 되는가'의 답. 0과 음수가 여기서 생긴다."""
    up: str
    down: str

    @classmethod
    def of(cls, n: str) -> "Diff":
        return cls(n + ONE, ONE)

    def __eq__(self, o: object) -> bool:
        return isinstance(o, Diff) and n_add(self.up, o.down) == n_add(o.up, self.down)

    def __hash__(self) -> int:
        s = self.short()
        return hash((s.up, s.down))

    def __add__(self, o: "Diff") -> "Diff":
        return Diff(n_add(self.up, o.up), n_add(self.down, o.down)).short()

    def __mul__(self, o: "Diff") -> "Diff":
        return Diff(n_add(n_mul(self.up, o.up), n_mul(self.down, o.down)),
                    n_add(n_mul(self.up, o.down), n_mul(self.down, o.up))).short()

    def short(self) -> "Diff":
        """양쪽에서 막대를 하나씩 짝지어 지운다. 막대는 적어도 하나씩 남긴다."""
        up, down = self.up, self.down
        while up != ONE and down != ONE:
            up, down = up[1:], down[1:]
        return Diff(up, down)

    @property
    def is_zero(self) -> bool:
        return self.up == self.down


@dataclass(frozen=True, eq=False)
class Frac:
    """'bottom에 무엇을 곱하면 top이 되는가'의 답. bottom은 0일 수 없다."""
    top: Diff
    bottom: Diff

    def __post_init__(self) -> None:
        if self.bottom.is_zero:
            raise ValueError("0으로 나눈 수는 만들 수 없다")

    @classmethod
    def of(cls, d: Diff) -> "Frac":
        return cls(d, Diff.of(ONE))

    def __eq__(self, o: object) -> bool:
        return isinstance(o, Frac) and self.top * o.bottom == o.top * self.bottom

    __hash__ = None  # 약분하지 않은 분수끼리도 같을 수 있어 해시를 쓰지 않는다

    def __add__(self, o: "Frac") -> "Frac":
        return Frac(self.top * o.bottom + o.top * self.bottom, self.bottom * o.bottom)

    def __mul__(self, o: "Frac") -> "Frac":
        return Frac(self.top * o.top, self.bottom * o.bottom)


def show(x) -> str:
    """사람이 읽을 이름. 계산에는 쓰지 않고 결과를 보여 줄 때만 쓴다."""
    if isinstance(x, str):
        return str(len(x))
    if isinstance(x, Diff):
        return str(len(x.up) - len(x.down))
    top, bottom = int(show(x.top)), int(show(x.bottom))
    if bottom < 0:
        top, bottom = -top, -bottom
    return str(top) if bottom == 1 else f"{top}/{bottom}"
