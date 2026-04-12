import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


@dataclass(frozen=True)
class SubjectStats:
    subject: str
    n: int
    mean: Optional[float]
    std: Optional[float]
    sem: Optional[float]


def _parse_float(value: str) -> Optional[float]:
    value = (value or "").strip()
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _mean(values: List[float]) -> Optional[float]:
    if not values:
        return None
    return sum(values) / len(values)


def _sample_std(values: List[float]) -> Optional[float]:
    n = len(values)
    if n < 2:
        return None
    mu = sum(values) / n
    var = sum((x - mu) ** 2 for x in values) / (n - 1)
    return math.sqrt(var)


def _sem(values: List[float]) -> Optional[float]:
    n = len(values)
    if n < 2:
        return None
    s = _sample_std(values)
    if s is None:
        return None
    return s / math.sqrt(n)


def compute_stats(rows: Iterable[dict]) -> List[SubjectStats]:
    results: List[SubjectStats] = []

    for row in rows:
        normalized_row = {
            str(k).lstrip("\ufeff").strip(): v for k, v in (row or {}).items()
        }

        subject = (normalized_row.get("科目") or "").strip()
        if not subject:
            continue

        scores: List[float] = []
        for key in ("分数1", "分数2", "分数3", "分数4"):
            v = _parse_float(str(normalized_row.get(key, "")))
            if v is not None:
                scores.append(v)

        std = _sample_std(scores)

        results.append(
            SubjectStats(
                subject=subject,
                n=len(scores),
                mean=_mean(scores),
                std=std,
                sem=(
                    (std / math.sqrt(len(scores)))
                    if (std is not None and len(scores) >= 2)
                    else None
                ),
            )
        )

    return results


def _format_num(x: Optional[float]) -> str:
    if x is None:
        return ""
    s = f"{x:.6f}"
    return s.rstrip("0").rstrip(".")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute mean and standard error of the sample mean (SEM) for each subject."
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        default=Path(__file__).with_name("historical_exam_scores_raw.csv"),
        help="Path to input CSV (default: historical_exam_scores_raw.csv next to this script).",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        help="Optional path to write stats CSV.",
    )

    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input CSV not found: {args.input}")

    with args.input.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        stats = compute_stats(reader)

    # Print to stdout
    header = ["科目", "n", "均值", "标准差σ", "样本均值标准误(SEM)"]
    print(",".join(header))
    for st in stats:
        print(
            ",".join(
                [
                    st.subject,
                    str(st.n),
                    _format_num(st.mean),
                    _format_num(st.std),
                    _format_num(st.sem),
                ]
            )
        )

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            for st in stats:
                w.writerow(
                    [
                        st.subject,
                        st.n,
                        _format_num(st.mean),
                        _format_num(st.std),
                        _format_num(st.sem),
                    ]
                )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
