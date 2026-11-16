CIF setup guide
===============

Use README.md as the current installation, configuration, run, and evaluation guide.
This file is retained for compatibility with earlier project notes.

Start the API from the repository root:
  python -m uvicorn api.main:app --host 127.0.0.1 --port 8000

Start the frontend in a second terminal:
  cd frontend
  npm ci
  npm run dev

Prerequisites: Neo4j with the CIF knowledge graph and ONLINE evidence vector index;
Ollama with llama3.2:3b and nomic-embed-text; Python dependencies from
requirements.txt; and Node.js/npm. Keep credentials in the local .env file.

The frontend uses the local API. Keep both terminals running while investigating.
The pipeline reports insufficient evidence when it cannot retrieve useful context.
