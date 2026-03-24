import streamlit as st
import httpx
import time
import uuid
from datetime import datetime

API_BASE = "http://127.0.0.1:8000/api/v1"

st.set_page_config(
    page_title="ResearchMind AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header { font-size: 2rem; font-weight: 600; color: #1f8a6e; }
    .sub-header { font-size: 0.95rem; color: #888; margin-bottom: 1.5rem; }
    .sub-question-item {
        background: #f0f4ff;
        border-radius: 6px;
        padding: 0.4rem 0.8rem;
        margin: 0.2rem 0;
        font-size: 0.9rem;
        border-left: 3px solid #6c63ff;
    }
    .status-ready { color: #1f8a6e; font-weight: 600; }
    .status-error { color: #e74c3c; font-weight: 600; }
    .report-container {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.5rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────

def check_api_health() -> bool:
    try:
        r = httpx.get(f"{API_BASE}/health", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


def run_research_api(
    query: str,
    session_id: str = "default",
    search_mode: str = "Both"
) -> dict:
    try:
        response = httpx.post(
            f"{API_BASE}/research",
            json={
                "query": query,
                "session_id": session_id,
                "search_mode": search_mode
            },
            timeout=300
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {
                "error": f"API error {response.status_code}: {response.text}",
                "report": "",
                "sub_questions": []
            }
    except httpx.TimeoutException:
        return {
            "error": "Request timed out. Try a simpler query.",
            "report": "",
            "sub_questions": []
        }
    except Exception as e:
        return {
            "error": f"Connection failed: {str(e)}",
            "report": "",
            "sub_questions": []
        }


def ingest_docs_api() -> dict:
    try:
        r = httpx.post(f"{API_BASE}/ingest", timeout=120)
        return r.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────

if "report" not in st.session_state:
    st.session_state.report = ""
if "sub_questions" not in st.session_state:
    st.session_state.sub_questions = []
if "last_query" not in st.session_state:
    st.session_state.last_query = ""
if "history" not in st.session_state:
    st.session_state.history = []
if "elapsed" not in st.session_state:
    st.session_state.elapsed = 0.0
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if "search_mode" not in st.session_state:
    st.session_state.search_mode = "Both"
if "is_running" not in st.session_state:
    st.session_state.is_running = False


# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────

with st.sidebar:

    # ── SECTION 1: STATUS + MODEL INFO ──
    st.markdown("## ⚙️ Settings")
    api_healthy = check_api_health()
    if api_healthy:
        st.markdown(
            '<p class="status-ready">● API Connected</p>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<p class="status-error">● API Offline — start uvicorn</p>',
            unsafe_allow_html=True
        )

    st.markdown("**Model**")
    st.code("qwen2.5:latest", language=None)
    st.markdown("**Embedder**")
    st.code("mxbai-embed-large", language=None)
    st.markdown("**Vector Store**")
    st.code("ChromaDB (local)", language=None)

    st.divider()

    # ── SECTION 2: SEARCH MODE ──
    st.markdown("**Search Mode**")
    search_mode = st.radio(
        label="search_mode_radio",
        options=["Both", "Web Only", "Internal Docs Only"],
        index=0,
        label_visibility="collapsed"
    )
    st.session_state.search_mode = search_mode

    if search_mode == "Internal Docs Only":
        st.info("Using uploaded documents only — no web search")
    elif search_mode == "Web Only":
        st.info("Using live web search only — no documents")
    else:
        st.info("Combining web search + internal documents")

    st.divider()

    # ── SECTION 3: DOCUMENT MANAGEMENT ──
    st.markdown("**Document Management**")

    uploaded_files = st.file_uploader(
        label="Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files:
        import os
        os.makedirs("./data/sample_docs", exist_ok=True)
        for f in uploaded_files:
            save_path = f"./data/sample_docs/{f.name}"
            with open(save_path, "wb") as out:
                out.write(f.getbuffer())
        st.success(f"Saved {len(uploaded_files)} file(s) — click Ingest")

    if st.button("Ingest to ChromaDB", use_container_width=True):
        with st.spinner("Ingesting documents into ChromaDB..."):
            result = ingest_docs_api()
            if result.get("status") == "success":
                st.success(result.get("message"))
            else:
                st.error(result.get("message", "Ingestion failed"))

    st.divider()

    # ── SECTION 4: MEMORY + HISTORY ──
    st.markdown("**Session Memory**")
    st.caption(f"Session ID: `{st.session_state.session_id}`")

    col_mem1, col_mem2 = st.columns(2)

    with col_mem1:
        if st.button("Clear Memory", use_container_width=True):
            try:
                httpx.delete(
                    f"{API_BASE}/memory/{st.session_state.session_id}",
                    timeout=10
                )
                st.success("Cleared")
            except Exception as e:
                st.error(f"Failed: {e}")

    with col_mem2:
        if st.button("New Session", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())[:8]
            st.session_state.report = ""
            st.session_state.sub_questions = []
            st.session_state.last_query = ""
            st.session_state.elapsed = 0.0
            st.session_state.is_running = False
            st.rerun()

    if st.session_state.history:
        st.markdown("**Query History**")
        for i, item in enumerate(
            reversed(st.session_state.history[-5:])
        ):
            label = item['query'][:28] + "..." \
                if len(item['query']) > 28 else item['query']
            if st.button(
                f"↩ {label}",
                key=f"hist_{i}",
                use_container_width=True
            ):
                st.session_state.last_query = item["query"]
                st.session_state.report = item["report"]

        if st.button("Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()


# ─────────────────────────────────────────
# MAIN AREA
# ─────────────────────────────────────────

st.markdown(
    '<p class="main-header">🔬 ResearchMind AI</p>',
    unsafe_allow_html=True
)
st.markdown(
    '<p class="sub-header">'
    'Multi-agent research assistant — '
    'LangGraph · LangChain · Local LLM · ChromaDB'
    '</p>',
    unsafe_allow_html=True
)

# ── QUERY INPUT ──
query = st.text_input(
    label="Research Query",
    value=st.session_state.last_query,
    placeholder="e.g. Who is the governor of PIF? / What is impact of AI?",
    label_visibility="collapsed"
)

col1, col2 = st.columns([3, 1])

with col1:
    run_btn = st.button(
        label="🚀 Run Research",
        use_container_width=True,
        disabled=not api_healthy or st.session_state.is_running
    )

with col2:
    clear_btn = st.button(
        label="🗑️ Clear",
        use_container_width=True
    )

# ── CLEAR ──
if clear_btn:
    st.session_state.report = ""
    st.session_state.sub_questions = []
    st.session_state.last_query = ""
    st.session_state.elapsed = 0.0
    st.session_state.is_running = False
    st.rerun()

# ── RUN RESEARCH ──
if run_btn and query.strip() and not st.session_state.is_running:
    st.session_state.is_running = True
    st.session_state.last_query = query

    with st.spinner(
        f"🤖 Agents working "
        f"[{st.session_state.search_mode} mode]... "
        f"please wait 30-90 seconds"
    ):
        start_time = time.time()
        progress = st.progress(0, text="Starting pipeline...")

        if st.session_state.search_mode == "Internal Docs Only":
            progress.progress(
                20,
                text="Searching internal documents..."
            )
        else:
            progress.progress(
                15,
                text="Planner generating sub-questions..."
            )

        result = run_research_api(
            query=query,
            session_id=st.session_state.session_id,
            search_mode=st.session_state.search_mode
        )

        progress.progress(100, text="Done!")
        time.sleep(0.3)
        progress.empty()

        st.session_state.elapsed = time.time() - start_time
        st.session_state.is_running = False

        if result.get("error"):
            st.error(f"❌ Error: {result['error']}")
        else:
            st.session_state.report = result.get("report", "")
            st.session_state.sub_questions = result.get(
                "sub_questions", []
            )
            st.session_state.history.append({
                "query": query,
                "report": st.session_state.report,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })

elif run_btn and st.session_state.is_running:
    st.warning("⏳ Research already running — please wait")

elif run_btn and not query.strip():
    st.warning("⚠️ Please enter a research query")


# ─────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────

# ── SUB QUESTIONS ──
if st.session_state.sub_questions:
    mode = st.session_state.search_mode
    if mode == "Internal Docs Only":
        st.markdown("#### 🔍 Direct Query (no sub-questions in doc mode)")
    else:
        st.markdown("#### 🧠 Planner Sub-questions")

    cols = st.columns(len(st.session_state.sub_questions))
    for i, (col, q) in enumerate(
        zip(cols, st.session_state.sub_questions)
    ):
        with col:
            st.markdown(
                f'<div class="sub-question-item">'
                f'<b>Q{i+1}</b> {q}</div>',
                unsafe_allow_html=True
            )

# ── TIMING ──
if st.session_state.elapsed > 0:
    st.caption(
        f"⏱️ Completed in {st.session_state.elapsed:.1f}s — "
        f"{datetime.now().strftime('%H:%M:%S')} — "
        f"Mode: {st.session_state.search_mode} — "
        f"Session: {st.session_state.session_id}"
    )

# ── REPORT ──
if st.session_state.report:
    st.markdown("#### 📄 Research Report")

    tab1, tab2 = st.tabs(["Rendered", "Raw Markdown"])

    with tab1:
        st.markdown(
            f'<div class="report-container">'
            f'{st.session_state.report}</div>',
            unsafe_allow_html=True
        )

    with tab2:
        st.code(st.session_state.report, language="markdown")

    st.download_button(
        label="⬇️ Download Report (.md)",
        data=st.session_state.report,
        file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
        mime="text/markdown"
    )