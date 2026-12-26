from pathlib import Path

import streamlit as st

from common.gemini import GeminiClient
from common.llm import ModelError
from task4.documents import chunk_documents
from task4.vector_store import ChromaStore
from task4.assistant import RAGAssistant


# Page configuration
st.set_page_config(
    page_title="OpsFlo - RAG Assistant",
    page_icon="📚",
    layout="wide"
)

# Project directory
ROOT = Path(__file__).resolve().parent

DOCS_PATH = ROOT / "task4" / "knowledge_base"
INDEX_PATH = ROOT / "data" / "chroma"

# Page heading
st.title("📚 Maintenance Knowledge Assistant")

st.caption(
    "Retrieval-Augmented Generation "
    "using Google Gemini and ChromaDB"
)

# Load document chunks
chunks = chunk_documents(DOCS_PATH)

# Dashboard
col1, col2, col3 = st.columns(3)

col1.metric(
    "Maintenance Documents",
    len({chunk.source for chunk in chunks})
)

col2.metric("Document Chunks", len(chunks))
col3.metric("Top-K Retrieval", 3)

# Display knowledge base
with st.expander("View Knowledge Base Documents"):

    for path in sorted(DOCS_PATH.glob("*.txt")):

        st.markdown(f"**{path.name}**")
        st.write(path.read_text(encoding="utf-8"))
        st.divider()

# Question input
st.subheader("Ask a Maintenance Question")

with st.form("rag_form"):

    question = st.text_area(
        "Enter your question",
        placeholder=(
            "Example: What information should be "
            "recorded for a motor temperature complaint?"
        ),
        height=120
    )

    submitted = st.form_submit_button(
        "Generate Answer",
        type="primary"
    )

# Process question
if submitted:

    st.session_state.pop("rag_result", None)

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            with st.spinner(
                "Retrieving documents and generating answer..."
            ):

                model = GeminiClient()

                vector_store = ChromaStore(
                    INDEX_PATH,
                    chunks,
                    model
                )

                assistant = RAGAssistant(
                    model,
                    vector_store,
                    top_k=3
                )

                result = assistant.ask(question)

            st.session_state["rag_result"] = result

        except ModelError as exc:

            st.error(str(exc))

        except Exception as exc:

            st.error(
                f"Unable to process question: "
                f"{type(exc).__name__}"
            )

# Display generated answer
result = st.session_state.get("rag_result")

if result:

    st.divider()
    st.subheader("AI-Generated Answer")

    if result["supported"]:

        st.success(
            "Answer supported by retrieved documents."
        )

    else:

        st.warning(
            "Insufficient information in knowledge base."
        )

    st.write(result["answer"])

    # Source references
    st.subheader("Cited Sources")

    if result["sources"]:

        for source in result["sources"]:
            st.code(source)

    else:

        st.info("No supporting sources available.")

    # Retrieved chunks
    st.subheader("Retrieved Document Chunks")

    for chunk in result["retrieved_chunks"]:

        with st.expander(
            f'{chunk["id"]} | '
            f'Similarity: {chunk["similarity"]:.4f}'
        ):

            st.write("**Source:**", chunk["source"])
            st.write(chunk["text"])

    # JSON output
    with st.expander("View Complete JSON Output"):

        st.json(result)

st.divider()

st.caption(
    "Powered by Google Gemini, Python and ChromaDB. "
    "Answers are based on synthetic maintenance documents."
)
