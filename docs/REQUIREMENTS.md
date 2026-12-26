# Assignment requirement traceability

| Task | Required functionality | Implementation | Verification |
|---|---|---|---|
| 1 | Accept natural-language maintenance complaint | task1/__main__.py, app.py | Five live complaints |
| 1 | Classify Electrical, Mechanical, Sensor, Unknown | task1/agent.py, common/gemini.py | All four observed |
| 1 | Assign Low, Medium, High | task1/agent.py | All three observed |
| 1 | Return structured JSON | Gemini schema plus Classification.parse | Live output and unit tests |
| 1 | Store result in SQL database | task1/database.py | History retrieved all five records |
| 4 | Use maintenance-related documents | task4/knowledge_base/ | Motor, pump, sensor references |
| 4 | Implement document chunking | task4/documents.py | Six chunks; overlap tests |
| 4 | Generate embeddings | common/gemini.py | 3,072 dimensions verified live |
| 4 | Store embeddings in a vector database | task4/vector_store.py | Persistent ChromaDB integration test |
| 4 | Retrieve relevant chunks | task4/vector_store.py and assistant.py | Live retrieval with scores |
| 4 | Generate LLM response grounded in context | task4/assistant.py and Gemini client | Three supported queries and one abstention |
| 4 | Display/log retrieved chunks | CLI structured JSON; rag_app.py | Observed live results |

## General submission instructions

- Clean, structured Python modules and separate web interfaces.
- README contains setup, dependency versions and execution commands.
- examples/ contains actual observed inputs and outputs; older fixture files are test doubles.
- docs/LEARNING_GUIDE.md explains the blocks and data flows.
- docs/DESIGN.md records assumptions, trade-offs and improvements.
- docs/TEST_RESULTS.txt contains the automated test output captured on Windows.
- Submit the actual GitHub repository URL, with reviewer access if private.

GitHub publication and final repository review are separate from implementation verification.
