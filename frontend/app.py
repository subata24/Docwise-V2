
import mimetypes
import os
import time
import uuid

import requests
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="DocWise | Document Intelligence",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# Styling
# --------------------------------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263244;
}

[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 12px;
    padding: 0.6rem;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    background: transparent;
}

[data-testid="stSidebar"] .stButton button {
    border-radius: 9px;
}

.hero {
    padding: 2rem;
    border-radius: 18px;
    background: linear-gradient(
        120deg,
        #691e37 0%,
        #8f3153 55%,
        #c45b7b 100%
    );
    color: white;
    margin-bottom: 1.5rem;
}

.hero h1 {
    font-family: 'Manrope', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    margin: 0;
    color: #ffffff;
}

.hero p {
    color: #fce7ef;
    font-size: 1rem;
    margin: 0.5rem 0 0 0;
}

.eyebrow {
    color: #fbcfe8;
    text-transform: uppercase;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.13em;
    margin-bottom: 0.5rem;
}

.metric-card {
    background: var(--secondary-background-color);
    border: 1px solid var(--border-color, #e5e7eb);
    border-radius: 14px;
    padding: 1rem 1.2rem;
    min-height: 105px;
}

.metric-label {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-bottom: 0.35rem;
}

.metric-value {
    font-family: 'Manrope', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    color: var(--text-color);
}

.section-heading {
    font-family: 'Manrope', sans-serif;
    font-size: 1.2rem;
    font-weight: 700;
    margin: 1.4rem 0 0.8rem 0;
}

.document-card {
    padding: 0.9rem 1rem;
    border: 1px solid #374151;
    border-radius: 12px;
    background: #1f2937;
    margin-bottom: 0.6rem;
}

.document-name {
    color: #f9fafb;
    font-weight: 600;
    overflow-wrap: anywhere;
}

.document-meta {
    color: #9ca3af;
    font-size: 0.78rem;
    margin-top: 0.25rem;
}

.stChatMessage {
    border-radius: 14px;
}

div[data-testid="stChatInput"] {
    border-radius: 14px;
}

button[kind="primary"] {
    border-radius: 10px;
}

</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------
# API configuration
# --------------------------------------------------

try:
    API_URL = (
        os.getenv("API_URL")
        or st.secrets.get("API_URL", "http://localhost:7860")
    )
except StreamlitSecretNotFoundError:
    API_URL = os.getenv("API_URL", "http://127.0.0.1:7860")

API_URL = API_URL.rstrip("/")


# --------------------------------------------------
# Session state
# --------------------------------------------------

defaults = {
    "user_id": str(uuid.uuid4())[:8],
    "session_id": str(uuid.uuid4())[:8],
    "messages": [],
    "docs": [],
    "uploaded_files": set(),
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# Supported file formats
# --------------------------------------------------

SUPPORTED_FORMATS = ["pdf", "docx", "txt", "md", "png"]


def get_content_type(filename):
    content_type, _ = mimetypes.guess_type(filename)

    if content_type:
        return content_type

    return "application/octet-stream"


def get_file_key(uploaded_file):
    return f"{uploaded_file.name}:{uploaded_file.size}"


# --------------------------------------------------
# API functions
# --------------------------------------------------

def api_online():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5,
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


def fetch_docs():
    try:
        response = requests.get(
            f"{API_URL}/documents/{st.session_state.user_id}",
            timeout=15,
        )

        if response.status_code == 200:
            return response.json()

        return []

    except requests.RequestException:
        return []


def upload_document(uploaded_file):
    try:
        response = requests.post(
            f"{API_URL}/documents/upload",
            params={"user_id": st.session_state.user_id},
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    get_content_type(uploaded_file.name),
                )
            },
            timeout=(15, 120),
        )

        if response.status_code == 200:
            return True, response.json()

        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        return False, detail

    except requests.RequestException as exc:
        return False, str(exc)


def status_label(status):
    return {
        "ready": "Ready",
        "processing": "Processing",
        "failed": "Failed",
    }.get(status, status or "Unknown")


# --------------------------------------------------
# Load documents
# --------------------------------------------------

st.session_state.docs = fetch_docs()

all_docs = st.session_state.docs

ready_docs = [
    doc for doc in all_docs
    if doc.get("status") == "ready"
]

processing_docs = [
    doc for doc in all_docs
    if doc.get("status") == "processing"
]

failed_docs = [
    doc for doc in all_docs
    if doc.get("status") == "failed"
]


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 📄 DocWise")
    st.caption("Your AI document workspace")

    st.divider()

    if api_online():
        st.success("Backend connected")
    else:
        st.error("Backend unavailable")

    st.caption(f"API endpoint: {API_URL}")

    st.divider()

    st.markdown("### Upload documents")
    st.caption("Supported: PDF, DOCX, TXT, MD, PNG")

    uploaded_files = st.file_uploader(
        "Choose files",
        type=SUPPORTED_FORMATS,
        accept_multiple_files=True,
        help="You can select multiple supported documents.",
    )

    if uploaded_files:
        st.caption(f"{len(uploaded_files)} file(s) selected")

        for uploaded_file in uploaded_files:
            st.caption(
                f"📎 {uploaded_file.name} "
                f"({uploaded_file.size / 1024:.1f} KB)"
            )

        if st.button(
            "Upload documents",
            type="primary",
            use_container_width=True,
        ):
            successful_uploads = 0

            progress = st.progress(0)
            status_area = st.empty()

            new_files = [
                file for file in uploaded_files
                if get_file_key(file) not in st.session_state.uploaded_files
            ]

            if not new_files:
                st.info("These files have already been uploaded in this session.")

            else:
                for index, uploaded_file in enumerate(new_files):

                    status_area.info(
                        f"Uploading {uploaded_file.name}..."
                    )

                    success, result = upload_document(uploaded_file)

                    if success:
                        st.session_state.uploaded_files.add(
                            get_file_key(uploaded_file)
                        )
                        successful_uploads += 1

                        status_area.success(
                            f"Uploaded: {uploaded_file.name}"
                        )
                    else:
                        status_area.error(
                            f"Failed: {uploaded_file.name} — {result}"
                        )

                    progress.progress(
                        (index + 1) / len(new_files)
                    )

                if successful_uploads:
                    st.success(
                        f"{successful_uploads} document(s) uploaded. "
                        "Processing may continue in the background."
                    )

                time.sleep(1)
                st.rerun()

    st.divider()

    st.markdown("### Your documents")

    if st.button("↻ Refresh documents", use_container_width=True):
        st.session_state.docs = fetch_docs()
        st.rerun()

    if not all_docs:
        st.caption("No documents uploaded yet.")

    else:
        for doc in all_docs:
            filename = doc.get("filename", "Unnamed document")
            status = doc.get("status", "unknown")
            chunks = doc.get("chunks", 0)

            icon = {
                "ready": "🟢",
                "processing": "🟡",
                "failed": "🔴",
            }.get(status, "📄")

            st.markdown(
                f"""
                <div class="document-card">
                    <div class="document-name">{icon} {filename}</div>
                    <div class="document-meta">
                        {status_label(status)} · {chunks} chunks
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if failed_docs:
        with st.expander("Documents with errors"):
            for doc in failed_docs:
                st.error(
                    f"{doc.get('filename', 'Document')} failed to process."
                )

    st.divider()

    st.markdown("### Chat settings")

    selected_ids = st.multiselect(
        "Select documents for chat",
        options=[doc["doc_id"] for doc in ready_docs],
        default=[doc["doc_id"] for doc in ready_docs],
        format_func=lambda doc_id: next(
            (
                doc.get("filename", doc_id)
                for doc in ready_docs
                if doc["doc_id"] == doc_id
            ),
            doc_id,
        ),
        help="Choose which ready documents should be used for answers.",
    )

    st.caption(f"{len(selected_ids)} document(s) selected")

    if st.button("Clear conversation", use_container_width=True):

        try:
            requests.delete(
                f"{API_URL}/chat/{st.session_state.session_id}",
                params={"user_id": st.session_state.user_id},
                timeout=10,
            )
        except requests.RequestException:
            pass

        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())[:8]

        st.rerun()


# --------------------------------------------------
# Main dashboard
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">AI-powered document intelligence</div>
        <h1> Where documents become insights.</h1>
        <p>
            Upload your files, ask questions, compare information,
            and get answers grounded in your documents.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Dashboard metrics
# --------------------------------------------------

metric_columns = st.columns(4)

metrics = [
    ("Total documents", len(all_docs)),
    ("Ready", len(ready_docs)),
    ("Processing", len(processing_docs)),
    ("Failed", len(failed_docs)),
]

for column, (label, value) in zip(metric_columns, metrics):
    with column:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# Document processing status
# --------------------------------------------------

if processing_docs:
    st.info(
        f"{len(processing_docs)} document(s) are still being processed. "
        "Refresh the document list in a few seconds."
    )

if failed_docs:
    st.warning(
        f"{len(failed_docs)} document(s) failed to process. "
        "Check the backend logs for details."
    )


# --------------------------------------------------
# Chat workspace
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">💬 Document chat</div>',
    unsafe_allow_html=True,
)

if not all_docs:
    st.info(
        "Your workspace is empty. Upload a PDF, DOCX, TXT, MD, or PNG "
        "from the sidebar to get started."
    )

elif not ready_docs:
    st.info(
        "Your documents are not ready yet. "
        "Refresh the document list after processing finishes."
    )

elif not selected_ids:
    st.warning(
        "Select at least one ready document from the sidebar "
        "to start chatting."
    )

else:

    st.caption(
        f"Chatting with {len(selected_ids)} selected document(s)."
    )

    # Display previous conversation
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # New question
    question = st.chat_input(
        "Ask a question about your documents..."
    )

    if question:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching your documents and generating an answer..."
            ):

                try:
                    response = requests.post(
                        f"{API_URL}/chat",
                        json={
                            "user_id": st.session_state.user_id,
                            "session_id": st.session_state.session_id,
                            "question": question,
                            "doc_ids": selected_ids,
                        },
                        timeout=(15, 300),
                    )

                    response.raise_for_status()
                    result = response.json()

                    answer = result.get(
                        "answer",
                        "The API returned no answer.",
                    )

                    sources = result.get("sources", [])

                    full_answer = answer

                    if sources:
                        full_answer += (
                            "\n\n**Sources:** "
                            + ", ".join(sources)
                        )

                    st.markdown(full_answer)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": full_answer,
                        }
                    )

                except requests.Timeout:
                    error_message = (
                        "The request took too long to complete. "
                        "Your backend may still be processing it. "
                        "Please try again."
                    )

                    st.error(error_message)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                        }
                    )

                except requests.HTTPError as exc:
                    try:
                        detail = exc.response.json().get(
                            "detail",
                            exc.response.text,
                        )
                    except (ValueError, AttributeError):
                        detail = str(exc)

                    error_message = f"API error: {detail}"

                    st.error(error_message)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                        }
                    )

                except requests.RequestException as exc:
                    error_message = (
                        f"Could not connect to the backend: {exc}"
                    )

                    st.error(error_message)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                        }
                    )

                except ValueError:
                    error_message = (
                        "The backend returned an invalid response."
                    )

                    st.error(error_message)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                        }
                    )
