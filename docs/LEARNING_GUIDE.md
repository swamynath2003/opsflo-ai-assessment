# Source-code walkthrough and interview preparation

## Task 1 — Intelligent Maintenance Agent

| File | Responsibility |
|---|---|
| task1/__main__.py | Parse classify/history commands; initialize repository and active Gemini client; print JSON or safe error |
| task1/agent.py | Define category and priority enums, structured schema and triage rubric; validate complaint and output; call repository |
| common/gemini.py | Read key from environment; call Gemini Interactions API with separate system instructions, complaint and response schema; parse JSON; report errors |
| task1/database.py | Create SQLite table, enforce allowed values, bind INSERT parameters, commit and read history |
| app.py | Input form, result display, JSON and metrics, persisted complaint history |

The application generates the ID and timestamp after validation, not Gemini. A failed API request or invalid classification produces an error rather than a fabricated record. The model is never allowed to execute arbitrary SQL. The app and CLI share a database when run from the repository root.

## Task 4 — Retrieval-Based AI Assistant

| File | Responsibility |
|---|---|
| task4/documents.py | Read text documents and build 80-word windows with 15-word overlap and stable source IDs |
| common/gemini.py | Generate document/query vectors using Gemini Embedding 001, validate vector count/dimensions and normalize |
| task4/vector_store.py | Create or reuse a corpus/model-fingerprinted Chroma collection, store embeddings and metadata, query top-k vectors |
| task4/assistant.py | Drop weak matches, build evidence-only prompt, validate JSON and source IDs, handle abstention, return all passed context |
| task4/__main__.py | Parse query/options and print result |
| rag_app.py | Independent UI for questions, answers, evidence, scores and JSON |

Documents and questions use retrieval-specific embedding task types; both use the same embedding model. Normalization allows cosine scoring from squared L2 distances. A relevant topic is not necessarily sufficient evidence, as the pump pressure example demonstrates: pump passages were retrieved, yet the requested pressure limit was absent and the model abstained.

## Tests

- tests/test_task1.py: valid/invalid classifications, SQL constraints, model failure, SQL injection and persistence.
- tests/test_task4.py: chunk boundaries, empty documents, retrieval and source visibility, threshold, unsupported answers, invalid schema and actual ChromaDB integration. The integration test runs in a subprocess to release file handles before temporary directory cleanup on Windows.
- tests/test_llm.py: mocked tests of the original OpenAI client retained in the repository. The Gemini adapter is the active live implementation and was exercised through examples.
- tests/fakes.py: deterministic response and embedding substitutes; not used by live paths.

## Interview questions

**What does your project do?** Two independent AI applications: maintenance complaint triage and a retrieval-augmented knowledge assistant.

**Why Gemini?** Natural-language understanding, structured JSON generation, text embeddings and available free-tier access for the development project, subject to quotas.

**What is agentic about Task 1?** It interprets a complaint, makes a classification decision, validates the result and invokes a controlled SQL write. It is a narrow workflow, not an autonomous multi-agent system.

**Why SQLite?** Simple local SQL persistence without external setup. Production concurrency may require PostgreSQL or MySQL.

**How do you prevent SQL injection?** Bound placeholders rather than SQL concatenation; database constraints also reject invalid category and priority values.

**What is RAG?** Retrieval-Augmented Generation: retrieve relevant evidence at query time and ask a model to respond from that evidence instead of relying solely on learned knowledge.

**What is an embedding?** A numeric representation of text meaning; related text tends to have similar vectors. Our tested model generated 3,072 dimensions.

**Why chunk documents?** Small passages can be retrieved individually; overlap preserves information across boundaries.

**Why ChromaDB?** A local persistent vector database that stores embeddings, text and metadata and supports similarity search.

**How is hallucination mitigated?** Evidence-only prompt, relevance filtering, citation ID validation and abstention. These do not guarantee that every generated claim follows the evidence.

**Why separate applications?** The tasks can be demonstrated independently on ports 8501/8502 while sharing only the model adapter.

**How do you measure quality?** Expert-labeled classification metrics (especially hazard recall), retrieval recall@k, groundedness/entailment and abstention tests. The five live classifications and four distinct RAG queries are functional checks, not a broad accuracy benchmark.

**What would you improve?** Human triage, approved knowledge documents, secure database deployment, authentication, monitoring, calibrated retrieval, evaluation and better grounding verification.
