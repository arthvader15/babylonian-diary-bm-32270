"""Compare seven sign types across photographs. No tablet dates enter the score."""

from collections import defaultdict
from itertools import combinations
from math import sqrt

TYPES = ("ABZ1", "ABZ318", "ABZ427", "ABZ449", "ABZ472", "ABZ480", "ABZ597")
TARGET = 32270
PEERS = (32252, 32529, 32149, 35184)


def vectors(rows):
    out = defaultdict(dict)
    for row in rows:
        key = row["kind"]
        fragment = out[int(row["museum"])]
        if key in fragment or key not in (*TYPES, "offset"):
            raise ValueError("Unexpected or repeated feature vector")
        fragment[key] = tuple(float(row[f"h{j:03d}"]) for j in range(144))
    return dict(out)


def centers(photos):
    result = {}
    for key in TYPES:
        v = [p[key] for p in photos.values() if key in p]
        result[key] = [sum(column) / len(v) for column in zip(*v, strict=True)]
    return result


def normalize(photo, center, adjust):
    common = photo["offset"] if adjust else [0.0] * 144
    patterns = {}
    for key in TYPES:
        if key not in photo:
            continue
        residual = [
            x - m - b for x, m, b in zip(photo[key], center[key], common, strict=True)
        ]
        norm = max(1e-6, sqrt(sum(x * x for x in residual)))
        patterns[key] = [x / norm for x in residual]
    return patterns


def score(a, b, minimum):
    shared = [key for key in TYPES if key in a and key in b]
    if len(shared) < minimum:
        return None
    similarities = [
        sum(x * y for x, y in zip(a[key], b[key], strict=True)) for key in shared
    ]
    return sum(similarities) / len(shared)


def rankings(read):
    """Rank among peers of BM 32270 and, separately, among all eligible pairs."""
    omitted = list(read("without_passage.tsv"))
    results = []
    for survey, minimum in [(2026, 5), (2024, 3)]:
        original = vectors(read(f"sign_means_{survey}.tsv.gz"))
        center = centers(original)
        masked = vectors(r for r in omitted if int(r["locations"]) == survey)
        if set(masked) != {TARGET, 32252}:
            raise ValueError("Expected new measurements on the two fragments only")
        for test, photos in [
            ("by sign", original),
            ("photo adjusted", original),
            ("passage omitted", original | masked),
        ]:
            normalized = {
                n: normalize(p, center, test == "photo adjusted")
                for n, p in photos.items()
            }
            pairs = []
            for a, b in combinations(sorted(normalized), 2):
                if test == "passage omitted" and TARGET not in (a, b):
                    continue
                value = score(normalized[a], normalized[b], minimum)
                if value is not None:
                    pairs.append((value, a, b))
            pairs.sort(reverse=True)
            peers = [pair for pair in pairs if TARGET in pair[1:]]
            for peer in [32252] if test == "passage omitted" else PEERS:
                row = next(pair for pair in peers if peer in pair[1:])
                results.append(
                    {
                        "survey": survey,
                        "comparison": test,
                        "fragment": f"BM {peer}",
                        "rank": peers.index(row) + 1,
                        "eligible_peers": len(peers),
                        "score": round(row[0], 7),
                        "rank_all_pairs": pairs.index(row) + 1
                        if test != "passage omitted"
                        else "",
                        "eligible_pairs": len(pairs)
                        if test != "passage omitted"
                        else "",
                    }
                )
    return results
