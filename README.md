# OpsFlo AI Developer Technical Assessment

Two selected solutions: **Task 1 — Intelligent Maintenance Agent** and **Task 4 — Retrieval-Based AI Assistant (RAG)**. Both are independently executable via a Python CLI and separate Streamlit applications. They share a Gemini client but have independent databases and workflows.

## Technologies

Python 3.12.10 (tested on Windows), Google GenAI SDK 3.12.0, Gemini 3.1 Flash-Lite for generation, Gemini Embedding 001 for RAG, SQLite, ChromaDB 1.5.9, Streamlit 1.69.0 and unittest.

## Setup

Clone the submitted GitHub repository and open a PowerShell terminal at its root. Install Python 3.12 and Git if needed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Create your own Gemini API key in [Google AI Studio](https://aistudio.google.com/api-keys). The project needs an eligible Gemini API project with model access and available quota. Free-tier availability is subject to eligibility and limits. Never commit a key or include it in a screenshot. Use synthetic inputs only.

Set the key privately in each terminal that runs a live application:

```powershell
$secure = Read-Host "Enter Gemini API key" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", $secure).Password
Remove-Variable secure
```

Optional: set `$env:GEMINI_CHAT_MODEL = "gemini-3.1-flash-lite"` (the default). The embedding model is `gemini-embedding-001`. Both applications require network access for live model calls. Previously saved Task 1 history and mocked unit tests can run without a key.

On Linux/macOS, create the environment with `python3.12 -m venv .venv` and replace the Windows Python executable path below with `.venv/bin/python`. In Bash, enter the key with `read -rsp "Gemini API key: " GEMINI_API_KEY; echo; export GEMINI_API_KEY`.

## Task 1 — Intelligent Maintenance Agent

Accepts a natural-language complaint and classifies it into Electrical, Mechanical, Sensor or Unknown, assigning Low, Medium or High priority. A structured model response is independently validated before a parameterized SQL insert. The successful record is returned as JSON with its database ID and timestamp.

```mermaid
flowchart LR
    A[Complaint] --> B[Gemini classification]
    B --> C{Validate fields}
    C -->|Valid| D[(SQLite)]
    D --> E[JSON result]
    C -->|Invalid| F[Error; no insert]
```

### CLI

```powershell
.\.venv\Scripts\python.exe -m task1 classify "The motor wiring is smoking and the machine has stopped"
.\.venv\Scripts\python.exe -m task1 history
```

### Standalone web app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open http://localhost:8501. Enter a complaint, analyze it, review its priority and reason, and inspect the JSON result and stored history. SQLite creates `data/complaints.db` on demand. Classifications are advisory, not confirmed diagnoses or operational safety decisions.

## Task 4 — Retrieval-Based AI Assistant

The synthetic knowledge base contains motor, pump and sensor text documents. An overlapping word-window splitter produces six chunks for the bundled corpus. Gemini produces normalized 3,072-dimensional vectors, ChromaDB stores document embeddings and metadata locally, and the query is embedded using the retrieval-query task type. Top-k retrieval and a heuristic cosine similarity threshold select context. Gemini generates a JSON answer from the context; the application checks cited IDs and abstains when evidence is insufficient. Both the answers and retrieved passages are visible.

```mermaid
flowchart TD
    A[Text documents] --> B[Overlapping chunks]
    B --> C[Gemini document embeddings]
    C --> D[(ChromaDB)]
    Q[User question] --> E[Gemini query embedding]
    E --> D
    D --> F[Top-k and similarity filter]
    F --> G[Evidence-only prompt to Gemini]
    G --> H[Validate JSON and cited IDs]
    H --> I[Answer or abstention plus retrieved passages]
```

### CLI

```powershell
.\.venv\Scripts\python.exe -m task4 "What information should be recorded for a motor temperature complaint?"
.\.venv\Scripts\python.exe -m task4 "What is the maximum operating pressure of pump model ABC?"
```

The second question should abstain because the synthetic documents do not specify model-specific pressure limits. The vector index is created under `data/chroma/` and reused when the corpus and model fingerprint match.

### Standalone web app

```powershell
.\.venv\Scripts\python.exe -m streamlit run rag_app.py --server.address 127.0.0.1 --server.port 8502
```

Open http://localhost:8502. Ask a question, examine the retrieved chunks, cited IDs, scores and complete JSON. It is a different application from Task 1; both may run in separate terminals and ports.

The CLI supports alternate UTF-8 text document and index paths, top-k and similarity controls. Scores are ranking signals, not accuracy probabilities; grounding safeguards do not guarantee factual entailment. The documents are training references, not manufacturer manuals.

## Tests and verification

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe -m pip check
```

Verified on Windows on 26 December 2026: **21 tests passed, zero errors/failures**, including actual ChromaDB indexing and retrieval using deterministic test embeddings, and SQLite persistence. Dependency check reported no broken requirements. The suite includes four legacy OpenAI-client tests, seven Task 1 tests and ten Task 4 tests. The active Gemini client was verified through live execution, not independently by these legacy client tests. See [test log](docs/TEST_RESULTS.txt).

Live demonstrations: all four categories and all three priorities observed in five Task 1 records; three supported Task 4 questions and one unsupported question correctly abstained. Both standalone Streamlit apps were launched and reported working. These examples are functional checks, not statistical model accuracy benchmarks.

## Repository structure

```text
common/              Shared model client and errors (Gemini active)
task1/               Complaint classification and SQLite repository
task4/               Chunking, ChromaDB and RAG answer pipeline
task4/knowledge_base/ Synthetic text documents
tests/               Automated tests
examples/            Sample scenarios and observed JSON outputs
docs/                Setup evidence, design, requirement mapping, code walkthrough
app.py               Task 1 Streamlit app
rag_app.py           Task 4 Streamlit app
requirements.txt     Pinned dependencies
.gitignore           Excludes virtual environment, secrets and local database files
```

## Documentation and examples

- [Requirement traceability](docs/REQUIREMENTS.md)
- [Assumptions, trade-offs and production improvements](docs/DESIGN.md)
- [Code walkthrough and interview preparation](docs/LEARNING_GUIDE.md)
- [Sample scenarios](examples/SCENARIOS.md)
- [Observed Task 1 JSON](examples/task1_live_output.json)
- [Observed Task 4 JSON](examples/task4_live_output.json)

The JSON files contain actual terminal responses from the live examples, copied into files for reproducibility of the demonstration record. Existing fixture output files, if present, are deterministic mocked examples rather than live model responses.

## Safety and limitations

This is a local technical assessment, not an industrial control system. Do not use its classifications or synthetic references for actual plant decisions. API responses vary, quota/network issues can occur, and validated schemas or source IDs cannot establish correctness. Do not publish API keys, `.venv/`, `data/`, or real maintenance logs. A reviewer should use their own authorized API key.


## Local Network Access

Both applications can also be accessed from devices
on the same reachable local network.

### Task 1
    python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501

### Task 4
    python -m streamlit run rag_app.py --server.address 0.0.0.0 --server.port 8502

Replace YOUR_IP with the host computer's local IPv4 address.

- Task 1: http://YOUR_IP:8501
- Task 4: http://YOUR_IP:8502

The host computer must remain running, and network access
must be permitted by its firewall. These applications
are intended for trusted local-network demonstrations.
