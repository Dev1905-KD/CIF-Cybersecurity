# CIF Cybersecurity Investigation Framework

CIF is an evidence-supported investigation and decision-support framework. It combines a Neo4j cybersecurity knowledge graph, semantic retrieval using Ollama embeddings, local LLM analysis, claim checks, multi-agent review, belief revision, simulation, and a final review decision. The system is not an autonomous security control and its outputs require analyst review.

## Project contents

- `rag/`, `knowledge_graph/`: graph, vector, and hybrid retrieval.
- `llm/`, `claim_verification/`, `agents/`: local generation and evidence/graph/consistency checks.
- `belief_graph/`, `belief_revision/`, `hypotheses/`, `simulation/`, `decision/`: downstream reasoning and decision support.
- `api/`, `frontend/`: FastAPI service and React/Vite interface.
- `data/processed/`: processed CSTI, NVD, CISA KEV, and MITRE data used by the project.
- `evaluation/`, `scripts/`: candidate benchmark, reproducible evaluation scripts, and saved run artifacts.

## Prerequisites

- Windows PowerShell, Python 3.10 or later, and Node.js with npm.
- A reachable Neo4j database. The project uses the environment variables `NEO4J_URI`, `NEO4J_USERNAME`, and `NEO4J_PASSWORD`.
- Ollama running locally with `llama3.2:3b` and `nomic-embed-text` available. Defaults are `http://localhost:11434`, `llama3.2:3b`, and `nomic-embed-text`; optional overrides are `OLLAMA_BASE_URL`, `LLM_MODEL`, and `EMBEDDING_MODEL`.
- A Neo4j `Evidence` vector index named `evidence_embedding_index`, using 768-dimensional cosine vectors. `python create_evidence_vector_index.py` creates or checks it. The index needs to be ONLINE before vector retrieval.

Create a local `.env` in the repository root with the Neo4j credentials. Do not commit credentials. The checked-in `.env` is local configuration and must remain private.

## Install

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The repository already contains a `venv` directory in this checkout; a clean installation can use `.venv` as above. If using the existing environment, activate `venv` instead.

Install frontend packages from the locked dependency file:

```powershell
cd frontend
npm ci
cd ..
```

## Run an investigation

Start the API from the repository root in one terminal:

```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
cd frontend
npm run dev
```

Open the local URL printed by Vite (normally `http://127.0.0.1:5173`). Check API availability at `http://127.0.0.1:8000/api/health`. Submit vulnerability, malware, actor, technique, or campaign queries through the interface. The API starts one pipeline instance; keep its terminal open while investigating.

Run a command-line investigation or the core demonstration from the repository root:

```powershell
python scripts/test_full_pipeline.py
```

The database and Ollama must be available for retrieval and generation. An `insufficient_evidence` result is an expected safe outcome when the retrieved context does not meet CIF's evidence checks.

## Data and graph setup

Processed source datasets are in `data/processed/`. The loaders under `knowledge_graph/` import their configured files into Neo4j. Inspect the loader and target database before importing: imports modify the database. `create_evidence_vector_index.py` only creates/checks the vector index. `rag/embedding_indexer.py` generates or updates embeddings and writes them to Neo4j; run it only when embeddings need to be refreshed. Do not reload datasets into a shared database without checking for duplicate or conflicting records.

The NVD JSON currently contains vulnerability IDs and descriptions. It does not provide normalized vendor/product fields in its processed record shape. CIF therefore reports structured affected products only when corresponding `Product` nodes and `AFFECTS` relationships exist; it does not infer those fields from free text.

## Evaluation

See [the submission readiness record](evaluation/submission_readiness.md) for the checks run in this checkout and the current annotation gate.

The 50-row file `evaluation/ground_truth.jsonl` is a candidate set, not a completed gold benchmark. Its current relevance and claim labels are pending independent human review. No retrieval precision/recall/MRR/nDCG or claim-classification score should be reported as final until relevant Evidence node IDs and exact generated claims have been independently annotated and adjudicated. Execution success and latency are separate system measurements, not correctness scores.

After annotation, run the pipeline on a new output path and calculate metrics:

```powershell
python scripts/run_cif_evaluation.py --dataset evaluation/ground_truth.jsonl --output evaluation/predictions_run.jsonl --annotation-queue evaluation/claim_annotation_queue_run.jsonl
python scripts/evaluate_cif.py --predictions evaluation/predictions_run.jsonl --dataset evaluation/ground_truth.jsonl --output evaluation/report_run.json --k 5
```

For a smoke check, add `--limit 3` and use new output paths. The runner uses timestamped paths by default and refuses to overwrite existing files. The evaluator reports unannotated metrics as null. `scripts/run_vector_evaluation.py` records vector-only retrieval; do not label its results as hybrid retrieval. The full pipeline routes CVE queries to exact CVE graph retrieval and other entity queries to general graph retrieval, alongside filtered vector evidence; it does not implement Reciprocal Rank Fusion.

Run a retrieval ablation with:

```powershell
python scripts/run_retrieval_ablation.py --dataset evaluation/ground_truth.jsonl --output evaluation/retrieval_ablation_run.jsonl
python scripts/evaluate_retrieval_ablation.py --predictions evaluation/retrieval_ablation_run.jsonl --dataset evaluation/ground_truth.jsonl --output evaluation/retrieval_ablation_report_run.json
```

The hybrid ablation is graph-first concatenation with ID deduplication. All three modes are reported separately, and unadjudicated rows are excluded.

Run the saved representative cases (known CVE, malware, actor, unknown CVE, cross-label VNC, exact actor, and exact campaign) with:

```powershell
python scripts/run_cif_evaluation.py --dataset evaluation/representative_smoke_cases.jsonl --output evaluation/predictions_smoke_run.jsonl --annotation-queue evaluation/claim_annotation_queue_smoke_run.jsonl
```

The unknown-CVE case is expected to return insufficient evidence. CIF does not generate an assessment from weak retrieval alone.

Run the local regression checks with:

```powershell
python -m unittest tests.test_research_evaluation -v
```

## Current limitations

- The benchmark still needs independent evidence and claim annotation and adjudication.
- Claim verification uses lexical/anchor heuristics; it is a screening signal, not proof of factual correctness.
- The graph does not guarantee normalized product/vendor coverage for all vulnerability records.
- Retrieval performance varies by source, graph coverage, embedding quality, and query wording. High cosine similarity alone does not establish relevance.
- A `Verified`, `Needs Review`, or risk label is a framework assessment and must be examined against the cited context before operational use.
- Reproduce all reported metrics from saved predictions and the exact adjudicated dataset; include annotation coverage and failure cases with any results.
