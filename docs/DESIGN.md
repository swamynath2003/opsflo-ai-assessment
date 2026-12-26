# Design decisions

## Assumptions made

- A complaint maps to one primary category (Electrical, Mechanical, Sensor or Unknown) and priority (Low, Medium or High); insufficient classification evidence maps to Unknown and unclear urgency to Medium.
- AI classification is advisory, not a confirmed diagnosis; plant safety and operating decisions require qualified personnel.
- SQLite is suitable for a single-user local demonstration.
- The knowledge base contains three synthetic text references, not real maintenance manuals. The default corpus yields six chunks.
- Gemini API access and permission to transmit synthetic examples are available. Live use depends on model access, quotas and network connectivity.
- The two Streamlit apps run independently on ports 8501 and 8502.

## Trade-offs considered

| Decision | Benefit | Limitation |
|---|---|---|
| Gemini LLM | Natural-language interpretation and structured output | Network/quota dependency, imperfect classification |
| Controlled classify/validate/store agent | Predictable data flow, no arbitrary model-generated SQL | Limited autonomy; one category and priority |
| SQLite | Portable SQL database, no server setup | Limited concurrency, local access control |
| Parameterized SQL and constraints | Protect against SQL injection and invalid enum values | Do not establish semantic correctness |
| Gemini embeddings | Semantic retrieval, no local transformer download | Remote API dependency and privacy considerations |
| ChromaDB | Persistent local vector indexing and retrieval | Local deployment requires retention/backup planning |
| 80-word chunks, 15-word overlap | Simple, preserves some boundary context | Can split sentences or duplicate text |
| Top-k 3, cosine threshold 0.30 | Small prompt, weak-match filtering | Heuristic threshold not calibrated; unrelated chunks can still be retrieved |
| Evidence-only prompt and citation validation | Grounded answer and explicit abstention | Cited IDs alone do not prove entailment; hallucinations remain possible |
| Separate Streamlit apps | Easy demos; no coupling of user interfaces | Local UI without production authentication |
| Unit tests with fakes plus live examples | Repeatable core checks and demonstrated integration | No statistically valid model accuracy measurement |

The normalized embeddings make cosine similarity equal to 1 minus half the squared Euclidean distance for unit vectors. ChromaDB uses the default squared L2 metric in this project. The corpus/model fingerprint avoids mixing different embedding spaces and enables reuse. Scores are not probabilities.

## Improvements in production

1. Evaluate classification against expert-labeled data (macro F1, per-category confusion matrices, High-priority recall) and introduce human escalation under an approved safety policy.
2. Migrate to PostgreSQL/MySQL with migrations, role-based permissions, encryption, audit logs and backups. Add idempotency for retries and concurrent users.
3. Use approved, versioned manufacturer documents and preserve page/section metadata; add document-level access controls and data retention policies.
4. Tune chunking, retrieval threshold and top-k using labeled queries; add reranking, claim-level evidence checks, adversarial prompt-injection evaluation and expert review.
5. Add robust timeout/retry policies, rate limits, logs with sensitive data redacted, operational monitoring and cost controls.
6. Add authentication and isolate user/tenant data, secure API keys in a secrets manager, and deploy the interfaces behind a controlled service.
7. Retain only authorized data; document model versions and evaluate changes before deployment.

## Verification scope

21 automated tests passed on Windows, including real ChromaDB persistence and retrieval with deterministic vectors. Five Task 1 live records and four distinct Task 4 live questions demonstrated the required functions. No claim of broad model accuracy or guaranteed hallucination prevention is made.
