"""Evaluate CIF predictions against human-reviewed ground truth."""
import argparse
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

LABELS = ("Supported", "Partially Supported", "Unsupported")
COMPLETED_ANNOTATION_STATES = {"complete", "adjudicated"}


def norm(value):
    return " ".join(str(value or "").strip().lower().split())


def as_list(value):
    return value if isinstance(value, list) else []


def get_path(obj, *path, default=None):
    for key in path:
        if not isinstance(obj, dict) or key not in obj:
            return default
        obj = obj[key]
    return obj



def evidence_keys(item):
    """
    Return all identifiers associated with a retrieved Evidence record,
    including IDs of entities connected through SUPPORTED_BY.
    """
    keys = set()

    for field in ("evidence_id", "entity_id", "reference", "id"):
        value = item.get(field)
        if value:
            keys.add(norm(value))

    # Include linked Vulnerability, Malware, ThreatActor,
    # AttackPattern, Campaign, and other entity identifiers.
    for entity in as_list(item.get("entities")):
        if not isinstance(entity, dict):
            continue

        entity_id = entity.get("id")
        if entity_id:
            keys.add(norm(entity_id))

    return keys



def collect_ranked_evidence(record, result):
    rows = record.get("ranked_semantic_evidence")
    if not isinstance(rows, list):
        rows = get_path(result, "retrieval", "ranked_semantic_evidence", default=[])
    if not isinstance(rows, list):
        rows = get_path(result, "adaptive_retrieval", "retrieval_result",
                        "ranked_semantic_evidence", default=[])
    return [x for x in rows if isinstance(x, dict)]



def retrieval_metrics(ranked, relevant, k):
    relevant = {norm(x) for x in relevant if norm(x)}

    if not relevant:
        return None

    hits = []

    for item in ranked[:k]:
        item_keys = evidence_keys(item)
        hits.append(int(bool(item_keys & relevant)))

    precision = sum(hits) / k
    matched_relevant = sum(hits)
    recall = len({
        key
        for item in ranked[:k]
        for key in evidence_keys(item)
        if key in relevant
    }) / len(relevant)

    mrr = next(
        (1.0 / i for i, hit in enumerate(hits, 1) if hit),
        0.0
    )

    dcg = sum(
        hit / math.log2(i + 1)
        for i, hit in enumerate(hits, 1)
    )

    ideal = min(len(relevant), k)
    idcg = sum(
        1 / math.log2(i + 1)
        for i in range(1, ideal + 1)
    )

    return {
        "precision": precision,
        "recall": recall,
        "mrr": mrr,
        "ndcg": dcg / idcg if idcg else 0.0
    }



def get_claim_predictions(result):
    claims = as_list(result.get("claim_verification")) if isinstance(result, dict) else []
    if not claims:
        claims = as_list(get_path(result, "multi_agent_verification",
                                  "evidence_agent", "claims", default=[]))
    return {norm(c.get("claim")): c.get("status") for c in claims
            if isinstance(c, dict) and c.get("claim")}


def classification_metrics(pairs):
    if not pairs:
        return None
    output, f1s = {}, []
    for label in LABELS:
        tp = sum(y == label and p == label for y, p in pairs)
        fp = sum(y != label and p == label for y, p in pairs)
        fn = sum(y == label and p != label for y, p in pairs)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        support = sum(y == label for y, _ in pairs)
        output[label] = {"precision": precision, "recall": recall,
                         "f1": f1, "support": support}
        f1s.append(f1)
    output["overall"] = {
        "accuracy": sum(y == p for y, p in pairs) / len(pairs),
        "macro_f1": sum(f1s) / len(f1s),
        "evaluated_claims": len(pairs),
        "note": "Macro-F1 includes all configured labels, including zero-support labels."
    }
    return output


def mean_metric(rows, key):
    return statistics.mean(row[key] for row in rows) if rows else None


def evaluate(predictions, ground_truth, k=5):
    if not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer")
    gt_by_query = {norm(row["query"]): row for row in ground_truth}
    retrieval_rows, claim_pairs, transition_rows, latencies = [], [], [], []
    claim_details, transition_details, per_query = [], [], []
    skipped = Counter()
    annotation_pending = 0
    semantic_record_total = 0

    for record in predictions:
        query = norm(record.get("query"))
        gold = gt_by_query.get(query)
        result = record.get("result", {})
        result_status = result.get("status") if isinstance(result, dict) else None
        execution_error = record.get("error") or (
            result.get("message") if result_status == "error" else None
        )
        row = {
            "query": record.get("query"),
            "pipeline_status": result_status,
        }
        latency = record.get("latency_ms")
        if isinstance(latency, (int, float)) and latency >= 0:
            latencies.append(float(latency))
        if execution_error:
            skipped["pipeline_errors"] += 1
            row["pipeline_error"] = execution_error
            per_query.append(row)
            continue
        if not gold:
            skipped["prediction_without_ground_truth"] += 1
            per_query.append(row)
            continue

        ranked = collect_ranked_evidence(record, result)
        semantic_record_total += len(ranked)
        relevant = gold.get("relevant_evidence", [])
        retrieval_annotation_status = str(
            gold.get("relevance_annotation_status", gold.get("annotation_status", "pending"))
        ).strip().lower()
        row["ranked_semantic_evidence_count"] = len(ranked)
        if retrieval_annotation_status not in COMPLETED_ANNOTATION_STATES:
            skipped["retrieval_relevance_annotation_pending"] += 1
        elif relevant and ranked:
            metrics = retrieval_metrics(ranked, relevant, k)
            retrieval_rows.append(metrics)
            row[f"retrieval_at_{k}"] = metrics
        elif not relevant:
            skipped["retrieval_relevance_labels_missing"] += 1
        else:
            skipped["retrieval_missing_ranked_semantic_records"] += 1

        predictions_by_claim = get_claim_predictions(result)
        matched = 0
        for item in as_list(gold.get("claim_labels")):
            claim = norm(item.get("claim"))
            expected = item.get("status")
            predicted = predictions_by_claim.get(claim)
            if expected in LABELS and predicted in LABELS:
                claim_pairs.append((expected, predicted))
                matched += 1
                match = "exact"
            else:
                skipped["claim_labels_unmatched_or_unadjudicated"] += 1
                match = "unmatched_or_unadjudicated"
            claim_details.append({"query": record.get("query"),
                                  "claim": item.get("claim"),
                                  "expected": expected, "predicted": predicted,
                                  "match": match})
        row["claim_labels_matched"] = matched
        row["generated_claims"] = len(predictions_by_claim)
        row["claim_labels_pending"] = max(0, len(predictions_by_claim) - matched)
        annotation_pending += row["claim_labels_pending"]

        # Directional transition evaluation: previous status + independently
        # expected new status are compared to the pipeline's actual revision.
        expected_transition = gold.get("expected_belief_transition")
        if isinstance(expected_transition, dict):
            expected_prev = norm(expected_transition.get("previous_status"))
            expected_new = norm(expected_transition.get("expected_new_status"))
            revisions = as_list(result.get("belief_revisions"))
            candidate = next((rev for rev in revisions
                              if not expected_transition.get("belief_id")
                              or rev.get("belief_id") == expected_transition.get("belief_id")), None)
            actual_prev = norm(candidate.get("previous_status")) if candidate else ""
            actual_new = norm(candidate.get("new_status")) if candidate else ""
            if expected_prev and expected_new and candidate:
                prev_match = actual_prev == expected_prev
                new_match = actual_new == expected_new
                transition_rows.append({"previous_status_match": prev_match,
                                         "new_status_match": new_match,
                                         "exact_transition_match": prev_match and new_match})
            else:
                skipped["belief_transition_unmeasurable"] += 1
            transition_details.append({
                "query": record.get("query"),
                "expected_previous_status": expected_transition.get("previous_status"),
                "expected_new_status": expected_transition.get("expected_new_status"),
                "actual_previous_status": candidate.get("previous_status") if candidate else None,
                "actual_new_status": candidate.get("new_status") if candidate else None,
                "exact_match": bool(candidate and actual_prev == expected_prev and actual_new == expected_new)
            })
        else:
            skipped["belief_transition_labels_missing"] += 1

        per_query.append(row)

    transition_metrics = None
    if transition_rows:
        transition_metrics = {
            "previous_status_accuracy": statistics.mean(x["previous_status_match"] for x in transition_rows),
            "revised_status_accuracy": statistics.mean(x["new_status_match"] for x in transition_rows),
            "exact_transition_accuracy": statistics.mean(x["exact_transition_match"] for x in transition_rows),
            "evaluated_transitions": len(transition_rows)
        }

    annotation_method_counts = {}
    for row in gt_by_query.values():
        status = str(row.get("relevance_annotation_status", row.get("annotation_status", "pending"))).strip().lower()
        if status in COMPLETED_ANNOTATION_STATES:
            method = row.get("metadata", {}).get("annotation_method", "not_recorded")
            annotation_method_counts[method] = annotation_method_counts.get(method, 0) + 1

    report = {
        "benchmark": {
            "ground_truth_queries": len(gt_by_query),
            "prediction_records": len(predictions),
            "queries_with_predictions": sum(
                1 for p in predictions
                if not p.get("error") and p.get("result", {}).get("status") != "error"
            ),
            "pipeline_errors": sum(
                1 for p in predictions
                if p.get("error") or p.get("result", {}).get("status") == "error"
            ),
            "insufficient_evidence_outcomes": sum(
                1 for p in predictions
                if p.get("result", {}).get("status") == "insufficient_evidence"
            ),
            "successful_investigation_outcomes": sum(
                1 for p in predictions
                if p.get("result", {}).get("status") == "success"
            ),
            "queries_with_adjudicated_relevance": sum(
                1 for row in gt_by_query.values()
                if str(row.get("relevance_annotation_status", row.get("annotation_status", "pending"))).strip().lower()
                in COMPLETED_ANNOTATION_STATES
            ),
            "relevance_annotation_method_counts": annotation_method_counts,
            "queries_with_ranked_semantic_records": sum(
                1 for p in predictions if collect_ranked_evidence(p, p.get("result", {}))),
            "ranked_semantic_records_total": semantic_record_total
        },
        "execution": {
            "attempted_queries": len(predictions),
            "completed_without_pipeline_error": sum(
                1 for p in predictions
                if not p.get("error") and p.get("result", {}).get("status") != "error"
            ),
            "pipeline_errors": sum(
                1 for p in predictions
                if p.get("error") or p.get("result", {}).get("status") == "error"
            ),
            "execution_success_rate": (
                sum(1 for p in predictions
                    if not p.get("error") and p.get("result", {}).get("status") != "error")
                / len(predictions) if predictions else None
            ),
            "note": "Execution success means no pipeline error; insufficient-evidence outcomes are counted as completed executions, not correct analyses."
        },
        f"retrieval_at_{k}": {
            "precision": mean_metric(retrieval_rows, "precision"),
            "recall": mean_metric(retrieval_rows, "recall"),
            "mrr": mean_metric(retrieval_rows, "mrr"),
            "ndcg": mean_metric(retrieval_rows, "ndcg"),
            "evaluated_queries": len(retrieval_rows),
            "scope": "Actual vector-ranked semantic evidence records returned by CIF."
        },
        "claim_verification": classification_metrics(claim_pairs),
        "claim_annotation_coverage": {
            "matched_human_labelled_claims": len(claim_pairs),
            "generated_claims_pending_annotation": annotation_pending,
            "note": "Only exact-text generated claims with human reference labels contribute to classification metrics."
        },
        "belief_transition": transition_metrics,
        "latency_ms": {
            "mean": statistics.mean(latencies) if latencies else None,
            "median": statistics.median(latencies) if latencies else None,
            "p95": sorted(latencies)[max(0, math.ceil(.95 * len(latencies)) - 1)] if latencies else None,
            "measured_queries": len(latencies)
        },
        "claim_match_details": claim_details,
        "belief_transition_details": transition_details,
        "per_query": per_query,
        "skipped_or_unmeasurable": dict(skipped),
        "interpretation": [
            "Retrieval scores use the saved ranked semantic vector results, not candidate counts or graph-only evidence.",
            "Claim metrics include only exact generated-claim matches with human reference labels.",
            "Belief transition metrics compare both previous and expected revised statuses.",
            "Null metrics mean there are not enough human reference labels; they are not zero scores.",
            "A benchmark is not research-grade until annotation coverage and query diversity are reviewed."
        ]
    }
    return report


def load_jsonl(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    rows = []
    try:
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path}, line {line_no}: {exc}") from exc
        return rows
    except ValueError:
        # Recover files written by the earlier runner, which joined complete
        # JSON records with the literal characters backslash+n. New files are
        # always written as ordinary JSONL by run_cif_evaluation.py.
        decoder = json.JSONDecoder()
        rows = []
        position = 0
        while position < len(text):
            while position < len(text):
                if text[position].isspace():
                    position += 1
                elif text.startswith("\\n", position):
                    position += 2
                else:
                    break
            if position >= len(text):
                break
            try:
                row, position = decoder.raw_decode(text, position)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}: invalid JSONL near character {position}: {exc}") from exc
            rows.append(row)
        return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", default="evaluation/predictions.jsonl")
    parser.add_argument("--dataset", default="evaluation/ground_truth.jsonl")
    parser.add_argument("--output", default="evaluation/report.json")
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    report = evaluate(load_jsonl(args.predictions), load_jsonl(args.dataset), args.k)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nSaved evaluation report to: {output}")


if __name__ == "__main__":
    main()
