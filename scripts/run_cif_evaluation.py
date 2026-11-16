"""
Run the CIF pipeline over a JSONL benchmark and preserve full ranked evidence.

Run from repository root:
  python scripts/run_cif_evaluation.py --dataset evaluation/ground_truth.jsonl

The runner does not change CIF reasoning or decision logic.
"""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def load_jsonl(path):
    rows = []
    with Path(path).open("r", encoding="utf-8-sig") as stream:
        for line_no, line in enumerate(stream, 1):
            if line.strip():
                item = json.loads(line)
                if not item.get("query"):
                    raise ValueError(f"Missing query at line {line_no}")
                rows.append(item)
    return rows


def write_jsonl_record(stream, record):
    """Write exactly one UTF-8 JSON object per physical line."""
    stream.write(json.dumps(record, ensure_ascii=False, default=str))
    stream.write("\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="evaluation/ground_truth.jsonl")
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    parser.add_argument("--output", default=f"evaluation/predictions_{run_id}.jsonl")
    parser.add_argument("--annotation-queue", default=f"evaluation/claim_annotation_queue_{run_id}.jsonl")
    parser.add_argument("--limit", type=int, help="Run only the first N cases for a smoke check.")
    parser.add_argument("--offset", type=int, default=0, help="Skip this many dataset cases before running.")
    args = parser.parse_args()

    cases = load_jsonl(args.dataset)
    if args.limit is not None:
        if args.limit < 1:
            parser.error("--limit must be a positive integer")
    if args.offset < 0:
        parser.error("--offset cannot be negative")
    cases = cases[args.offset:]
    if args.limit is not None:
        cases = cases[:args.limit]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    annotation_path = Path(args.annotation_queue)
    annotation_path.parent.mkdir(parents=True, exist_ok=True)

    for path in (output, annotation_path):
        if path.exists():
            parser.error(f"Refusing to overwrite existing file: {path}")

    from rag.crag_llama_pipeline import CRAGLlamaPipeline

    pipeline = CRAGLlamaPipeline()
    annotation_rows = []
    try:
        with output.open("x", encoding="utf-8", newline="") as out:
            for index, case in enumerate(cases, 1):
                query = case["query"]
                print(f"[{index}/{len(cases)}] {query}")
                start = time.perf_counter()
                try:
                    result = pipeline.run(query)
                    latency_ms = (time.perf_counter() - start) * 1000
                    retrieval = result.get("retrieval", {}) if isinstance(result, dict) else {}
                    ranked = retrieval.get("ranked_semantic_evidence", [])
                    pipeline_error = None
                    if isinstance(result, dict) and result.get("status") == "error":
                        pipeline_error = result.get("message", "Pipeline returned status=error")
                    adaptive_status = (
                        result.get("adaptive_retrieval", {}).get("status")
                        if isinstance(result, dict)
                        and isinstance(result.get("adaptive_retrieval"), dict)
                        else None
                    )
                    if adaptive_status == "error":
                        pipeline_error = pipeline_error or result.get(
                            "adaptive_retrieval", {}
                        ).get("retrieval_result", {}).get(
                            "message", "Adaptive retrieval returned status=error"
                        )
                    record = {
                        "query": query,
                        "result": result,
                        "latency_ms": round(latency_ms, 2),
                        "ranked_semantic_evidence": ranked,
                        "benchmark_metadata": case.get("metadata", {}),
                        "error": pipeline_error,
                    }
                    write_jsonl_record(out, record)
                    out.flush()
                    if pipeline_error:
                        print(f"  FAILED in {latency_ms:.0f} ms: {pipeline_error}")
                        continue
                    print(f"  completed in {latency_ms:.0f} ms; ranked semantic records: {len(ranked)}")

                    claims = result.get("claim_verification", []) if isinstance(result, dict) else []
                    if isinstance(claims, dict):
                        claims = claims.get("claims", [])
                    if not claims and isinstance(result, dict):
                        claims = result.get("multi_agent_verification", {}).get("evidence_agent", {}).get("claims", [])
                    for claim_item in claims if isinstance(claims, list) else []:
                        if isinstance(claim_item, dict) and claim_item.get("claim"):
                            annotation_rows.append({
                                "query": query,
                                "claim": claim_item["claim"],
                                "model_predicted_status": claim_item.get("status"),
                                "independent_label": None,
                                "evidence_refs": [],
                                "annotator": None,
                                "annotation_rationale": None,
                                "annotation_status": "pending_independent_review"
                            })
                except Exception as exc:
                    latency_ms = (time.perf_counter() - start) * 1000
                    record = {"query": query, "error": f"{type(exc).__name__}: {exc}",
                              "latency_ms": round(latency_ms, 2),
                              "benchmark_metadata": case.get("metadata", {})}
                    write_jsonl_record(out, record)
                    out.flush()
                    print(f"  FAILED: {record['error']}")
    finally:
        pipeline.close()

    with annotation_path.open("x", encoding="utf-8", newline="") as stream:
        for item in annotation_rows:
            write_jsonl_record(stream, item)

    print(f"\nSaved raw predictions to {output}")
    print(f"Saved {len(annotation_rows)} claim annotation tasks to {annotation_path}")
    print("Claim labels are deliberately blank until independently adjudicated against cited source evidence.")


if __name__ == "__main__":
    main()
