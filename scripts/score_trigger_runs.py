from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


LABELS = (
    "request-refiner",
    "ai-answer-critic",
    "debug-diagnosis-reset",
    "prompt-optimizer",
    "none",
)
ROUTED_LABELS = (
    "request-refiner",
    "ai-answer-critic",
    "debug-diagnosis-reset",
)


def safe_div(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def score(expected: dict[str, str], predicted: dict[str, str]) -> dict:
    missing = sorted(set(expected) - set(predicted))
    extras = sorted(set(predicted) - set(expected))
    invalid = sorted(
        item_id for item_id, label in predicted.items() if label not in LABELS
    )
    if missing or extras or invalid:
        raise ValueError(
            f"invalid prediction set: missing={missing}, extras={extras}, invalid={invalid}"
        )

    total = len(expected)
    routing_correct = sum(predicted[item_id] == label for item_id, label in expected.items())

    expected_trigger = {item_id: label != "none" for item_id, label in expected.items()}
    predicted_trigger = {
        item_id: predicted[item_id] != "none" for item_id in expected
    }
    tp = sum(expected_trigger[i] and predicted_trigger[i] for i in expected)
    fp = sum(not expected_trigger[i] and predicted_trigger[i] for i in expected)
    fn = sum(expected_trigger[i] and not predicted_trigger[i] for i in expected)
    tn = sum(not expected_trigger[i] and not predicted_trigger[i] for i in expected)
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)

    per_label = {}
    for label in ROUTED_LABELS:
        label_tp = sum(
            expected[i] == label and predicted[i] == label for i in expected
        )
        label_fp = sum(
            expected[i] != label and predicted[i] == label for i in expected
        )
        label_fn = sum(
            expected[i] == label and predicted[i] != label for i in expected
        )
        label_precision = safe_div(label_tp, label_tp + label_fp)
        label_recall = safe_div(label_tp, label_tp + label_fn)
        per_label[label] = {
            "precision": label_precision,
            "recall": label_recall,
            "f1": safe_div(
                2 * label_precision * label_recall,
                label_precision + label_recall,
            ),
        }

    return {
        "total": total,
        "routing_accuracy": safe_div(routing_correct, total),
        "trigger_precision": precision,
        "trigger_recall": recall,
        "trigger_f1": f1,
        "false_positive_rate": safe_div(fp, fp + tn),
        "confusion": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "per_label": per_label,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--eval-set",
        type=Path,
        default=Path("audit/trigger-evaluation-set.json"),
    )
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    eval_items = json.loads(args.eval_set.read_text(encoding="utf-8-sig"))
    expected = {item["id"]: item["expected"] for item in eval_items}
    split_by_id = {}
    for item in eval_items:
        match = re.search(r"(\d+)$", item["id"])
        if not match:
            raise ValueError(f"evaluation id must end in a number: {item['id']}")
        split_by_id[item["id"]] = "development" if int(match.group(1)) <= 8 else "heldout"
    run_payloads = [
        json.loads(path.read_text(encoding="utf-8-sig")) for path in args.runs
    ]

    results = []
    votes: dict[str, Counter[str]] = defaultdict(Counter)
    for path, payload in zip(args.runs, run_payloads, strict=True):
        predictions = payload["predictions"]
        result = score(expected, predictions)
        result["splits"] = {}
        for split_name in ("development", "heldout"):
            split_expected = {
                item_id: label
                for item_id, label in expected.items()
                if split_by_id[item_id] == split_name
            }
            split_predictions = {
                item_id: predictions[item_id] for item_id in split_expected
            }
            result["splits"][split_name] = score(
                split_expected, split_predictions
            )
        result["run"] = str(path)
        results.append(result)
        for item_id, label in predictions.items():
            votes[item_id][label] += 1

    majority = {}
    ties = []
    for item_id, counts in votes.items():
        ranked = counts.most_common()
        if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
            ties.append(item_id)
        majority[item_id] = ranked[0][0]

    output = {
        "runs": results,
        "majority_vote": score(expected, majority),
        "majority_vote_splits": {
            split_name: score(
                {
                    item_id: label
                    for item_id, label in expected.items()
                    if split_by_id[item_id] == split_name
                },
                {
                    item_id: majority[item_id]
                    for item_id in expected
                    if split_by_id[item_id] == split_name
                },
            )
            for split_name in ("development", "heldout")
        },
        "ties": ties,
        "disagreements": {
            item_id: dict(counts)
            for item_id, counts in votes.items()
            if len(counts) > 1
        },
    }
    rendered = json.dumps(output, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
