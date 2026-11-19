# CIF 50-query benchmark: annotation and execution protocol

## Visual results

See [visual_results.md](visual_results.md) for the saved retrieval, latency, and annotation coverage charts. These figures use single-annotator evaluation files and are preliminary; the current ground_truth.jsonl benchmark still needs independent adjudication before its scores are reported as final.


## Dataset
`ground_truth.jsonl` contains 50 source-grounded query cases:
- 15 NVD CVE vulnerability investigations
- 10 CISA Known Exploited Vulnerability investigations
- 10 MITRE ATT&CK technique investigations
- 8 MITRE malware investigations
- 4 MITRE intrusion-set / threat actor investigations
- 3 MITRE campaign investigations

The current 50 rows are candidate cases. Their `annotation_status` is pending, so the prefilled `relevant_evidence` values are not gold labels and **must not be used to report retrieval quality** until a human has checked each query against the Neo4j Evidence records and marked the row `adjudicated`. Record the exact Evidence node IDs in `relevant_evidence`; do not assume a CVE, ATT&CK, or source-record identifier is an Evidence ID. The evaluator also recognizes linked entity IDs to support documented mappings, but human adjudication is still required.

## Ranked semantic evidence
The retrieval pipeline now preserves the complete top-8 vector ranking in:
`result.retrieval.ranked_semantic_evidence`
Each record includes the fields returned by `VectorRetriever` (e.g. id, entity_id, source, claim, similarity, entities). The relevance-filtered subset remains separately available as `relevant_semantic_evidence`. Ranking and filtering behavior are unchanged.

## Independent claim annotation
Run the benchmark first. The runner creates a uniquely named claim annotation queue with every generated claim and CIF's predicted label. For each claim, an annotator must:
1. Read the claim without treating CIF's predicted label as evidence.
2. Check the source record(s) in the authoritative dataset/reference, and record exact `evidence_refs`.
3. Assign exactly one label:
   - `Supported`: all material factual parts are directly supported.
   - `Partially Supported`: at least one material part is supported, but another is missing, over-specific, or not established.
   - `Unsupported`: the cited evidence does not support the claim, or it conflicts with the source.
4. Add a concise rationale and annotator identifier.
5. Copy the exact generated claim text into that query's `claim_labels` list in `ground_truth.jsonl`, with `status` set to the independent label.
6. Mark a query `adjudicated` only after its relevance labels (and claim labels, when present) have been independently checked. A pending row is excluded from retrieval metrics.

Do not label based on model agreement, similarity score alone, or CIF's verifier output. Ideally use two annotators and adjudicate disagreements. Keep the raw annotation queue and adjudication record for auditability.

## Belief-transition annotation
For each query, inspect the initial belief and the independently verified evidence. Add this object to its ground-truth row only after adjudication:
```json
"expected_belief_transition": {
  "belief_id": "optional exact belief ID",
  "previous_status": "needs_review",
  "expected_new_status": "supported"
}
```
Allowed statuses must match CIF's own vocabulary (e.g. `unknown`, `needs_review`, `supported`, `inconsistent`). The evaluator compares both previous and revised status. Do not derive expected status from the actual CIF revision; decide it independently from the source evidence and the declared project policy.

## Run
From the repository root with the existing virtual environment and local Neo4j/Ollama services running:

```powershell
python scripts/run_cif_evaluation.py --dataset evaluation/ground_truth.jsonl --output evaluation/predictions_run.jsonl --annotation-queue evaluation/claim_annotation_queue_run.jsonl
python scripts/evaluate_cif.py --predictions evaluation/predictions_run.jsonl --dataset evaluation/ground_truth.jsonl --output evaluation/report_run.json --k 5
```

For a short smoke run, add `--limit 3` and choose new output paths. Existing files are never overwritten. The runner also chooses timestamped output names by default.

## Graph/vector ablation
Run graph-only, vector-only, and hybrid retrieval separately with:

```powershell
python scripts/run_retrieval_ablation.py --dataset evaluation/ground_truth.jsonl --output evaluation/retrieval_ablation_run.jsonl
python scripts/evaluate_retrieval_ablation.py --predictions evaluation/retrieval_ablation_run.jsonl --dataset evaluation/ground_truth.jsonl --output evaluation/retrieval_ablation_report_run.json
```

The graph-only mode uses exact CVE graph evidence for CVE queries and ranked entity graph matches for other queries. Hybrid mode places graph results first, then vector results, deduplicating by ID. It is simple graph-first concatenation, not Reciprocal Rank Fusion. The evaluator reports null metrics until labels are adjudicated.

The runner is sequential because the current pipeline owns stateful Neo4j resources. Expect the full run to take substantially longer than the single-query smoke test. Preserve the raw predictions.

## Reporting
Report retrieval metrics only for adjudicated queries with ranked records and a mapped relevant-evidence key. Report claim metrics only for exact-text claims with independent labels. Report belief-transition accuracy only for independently annotated transitions. Missing annotations or unmapped identifiers must be shown as coverage gaps, not converted to zero or inferred labels. Execution success and latency can be reported separately from analytical correctness. The evaluator can read the legacy predictions file whose records were joined by literal `\n`, but new runs are written as valid JSONL.
