"""Agreement between two raters (e.g. the LLM judge and a teacher).

Pure functions with no dependencies, so the stage-2 headline number is easy to
audit and unit-test.
"""

from collections.abc import Sequence


def _check(a: Sequence[int], b: Sequence[int]) -> None:
    if len(a) != len(b):
        raise ValueError(f"length mismatch: {len(a)} vs {len(b)}")
    if not a:
        raise ValueError("no ratings")


def exact_agreement(a: Sequence[int], b: Sequence[int]) -> float:
    _check(a, b)
    return sum(x == y for x, y in zip(a, b)) / len(a)


def within_one(a: Sequence[int], b: Sequence[int]) -> float:
    _check(a, b)
    return sum(abs(x - y) <= 1 for x, y in zip(a, b)) / len(a)


def quadratic_weighted_kappa(
    a: Sequence[int], b: Sequence[int], min_rating: int = 1, max_rating: int = 5
) -> float:
    """Cohen's kappa with quadratic weights: 1 = perfect, 0 = chance, <0 = worse than chance."""
    _check(a, b)
    k = max_rating - min_rating + 1
    observed = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        observed[x - min_rating][y - min_rating] += 1

    n = len(a)
    hist_a = [sum(row) for row in observed]
    hist_b = [sum(observed[i][j] for i in range(k)) for j in range(k)]

    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            expected = hist_a[i] * hist_b[j] / n
            num += w * observed[i][j]
            den += w * expected
    return 1.0 if den == 0 else 1.0 - num / den


def _ranks(values: Sequence[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1  # ties share the average rank
        for t in range(i, j + 1):
            ranks[order[t]] = avg
        i = j + 1
    return ranks


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    _check(a, b)
    ra, rb = _ranks(a), _ranks(b)
    n = len(ra)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if va == 0 or vb == 0:
        return float("nan")
    return cov / (va * vb) ** 0.5
