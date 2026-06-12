"""
Customer Support RAG Chatbot — Streamlit UI
Run: python -m streamlit run app.py
"""
import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Support AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

from config import COMPANY_INFO, GEMINI_API_KEY

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600;700&family=Geist+Mono:wght@400;500&display=swap');

*, html, body { font-family: 'Geist', sans-serif !important; }

/* ── Base ── */
.stApp { background: #080c12; }
.block-container { padding-top: 1.5rem !important; max-width: 1100px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0d1117 !important;
    border-right: 1px solid #1e2733;
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown li,
[data-testid="stSidebar"] label { color: #8b949e !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #e6edf3 !important; }

/* ── Header card ── */
.hero {
    background: linear-gradient(135deg, #0d1f3c 0%, #0d1117 60%);
    border: 1px solid #1c3657;
    border-radius: 16px;
    padding: 32px 40px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(56,139,253,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-size: 1.75rem;
    font-weight: 700;
    color: #e6edf3;
    margin: 0 0 6px 0;
    letter-spacing: -0.5px;
}
.hero-title span { color: #388bfd; }
.hero-sub { color: #6e7681; font-size: 0.9rem; margin: 0; }

/* ── Stat chips ── */
.stats-row { display: flex; gap: 10px; margin: 16px 0 0 0; }
.stat-chip {
    background: rgba(56,139,253,0.08);
    border: 1px solid rgba(56,139,253,0.2);
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.78rem;
    color: #58a6ff;
    font-weight: 500;
}
.stat-chip.green {
    background: rgba(63,185,80,0.08);
    border-color: rgba(63,185,80,0.2);
    color: #3fb950;
}
.stat-chip.grey {
    background: rgba(110,118,129,0.1);
    border-color: rgba(110,118,129,0.2);
    color: #8b949e;
}

/* ── Section label ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #6e7681;
    margin: 0 0 10px 0;
}

/* ── Quick action buttons ── */
div[data-testid="stHorizontalBlock"] .stButton > button {
    background: #0d1117 !important;
    color: #c9d1d9 !important;
    border: 1px solid #1e2733 !important;
    border-radius: 10px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 10px 8px !important;
    transition: all 0.15s ease !important;
    width: 100% !important;
    text-align: left !important;
}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {
    background: #161b22 !important;
    border-color: #388bfd !important;
    color: #58a6ff !important;
    transform: translateY(-1px);
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: #0d1117 !important;
    border: 1px solid #1e2733 !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    margin: 5px 0 !important;
}
[data-testid="stChatMessage"] p { color: #c9d1d9 !important; line-height: 1.65 !important; }
[data-testid="stChatMessage"] code {
    background: #161b22 !important;
    color: #79c0ff !important;
    font-family: 'Geist Mono', monospace !important;
    border-radius: 4px !important;
    padding: 1px 6px !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] textarea {
    background: #0d1117 !important;
    border: 1px solid #1e2733 !important;
    border-radius: 12px !important;
    color: #e6edf3 !important;
    font-family: 'Geist', sans-serif !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #388bfd !important;
    box-shadow: 0 0 0 3px rgba(56,139,253,0.1) !important;
}
[data-testid="stChatInputSubmitButton"] svg { fill: #388bfd !important; }

/* ── Sidebar button ── */
[data-testid="stSidebar"] .stButton > button {
    background: #161b22 !important;
    color: #c9d1d9 !important;
    border: 1px solid #1e2733 !important;
    border-radius: 8px !important;
    width: 100% !important;
    font-size: 0.85rem !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #388bfd !important;
    color: #58a6ff !important;
}

/* Primary sidebar button */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #1f6feb !important;
    color: white !important;
    border: none !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background: #388bfd !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: #0d1117 !important;
    border: 1px dashed #1e2733 !important;
    border-radius: 10px !important;
}

/* ── Alerts ── */
.stSuccess { background: #0d2818 !important; border-left: 3px solid #3fb950 !important; border-radius: 8px !important; }
.stInfo    { background: #0c1f38 !important; border-left: 3px solid #388bfd !important; border-radius: 8px !important; }
.stWarning { background: #271d06 !important; border-left: 3px solid #d29922 !important; border-radius: 8px !important; }
.stError   { background: #200e0e !important; border-left: 3px solid #f85149 !important; border-radius: 8px !important; }
.stSuccess p, .stInfo p, .stWarning p, .stError p { color: #c9d1d9 !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: #0d1117 !important;
    border: 1px solid #1e2733 !important;
    border-radius: 8px !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: #0d1117;
    border: 1px solid #1e2733;
    border-radius: 10px;
    padding: 14px !important;
    text-align: center;
}
[data-testid="stMetricValue"] { color: #388bfd !important; font-weight: 700 !important; font-size: 1.5rem !important; }
[data-testid="stMetricLabel"] { color: #6e7681 !important; font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 0.05em; }

/* ── Divider ── */
hr { border-color: #1e2733 !important; margin: 12px 0 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #1e2733; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #388bfd; }
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "display" not in st.session_state:
    st.session_state.display = []
if "engine" not in st.session_state:
    st.session_state.engine = None


def get_engine():
    if st.session_state.engine is None:
        if not GEMINI_API_KEY:
            return None
        from rag_engine import RAGEngine
        st.session_state.engine = RAGEngine()
    return st.session_state.engine


def send_message(text: str):
    st.session_state.display.append({"role": "user", "content": text})
    st.session_state.history.append({"role": "user", "parts": [text]})

    engine = get_engine()
    if not engine:
        reply = "❌ GEMINI_API_KEY is not configured. Please check your `.env` file."
        st.session_state.display.append({"role": "assistant", "content": reply})
        return

    try:
        response_text, updated_history = engine.chat(st.session_state.history)
        st.session_state.history = updated_history
        st.session_state.display.append({"role": "assistant", "content": response_text})
    except Exception as e:
        err = f"❌ Error: {str(e)}"
        st.session_state.display.append({"role": "assistant", "content": err})


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🤖 Support AI")
    st.markdown("---")

    # API status — only show if there's a problem
    if not GEMINI_API_KEY:
        st.error("**API Key missing**\nAdd `GEMINI_API_KEY` to your `.env` file.")

    # Company info
    st.markdown("**Company**")
    st.markdown(f"🏢 {COMPANY_INFO['name']}")
    st.markdown(f"📧 {COMPANY_INFO['email']}")
    st.markdown(f"📞 {COMPANY_INFO['phone']}")
    st.markdown("---")

    # Knowledge base stats
    from utils.vector_store import VectorStore
    vs = VectorStore()
    doc_count = vs.get_count()
    indexed_files = vs.get_files()

    st.markdown("**Knowledge Base**")
    m1, m2 = st.columns(2)
    m1.metric("Chunks", doc_count)
    m2.metric("Files", len(indexed_files))

    if indexed_files:
        with st.expander(f"View {len(indexed_files)} indexed file(s)"):
            for f in indexed_files:
                st.markdown(f"📄 `{f}`")
    else:
        st.caption("No documents indexed yet.")

    st.markdown("---")

    # Upload
    st.markdown("**Upload Documents**")
    uploaded = st.file_uploader(
        "PDF, TXT or MD",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded:
        if st.button("Index Documents", type="primary"):
            os.makedirs("./data", exist_ok=True)
            from utils.pdf_processor import process_pdf, process_text_file
            all_chunks = []

            for uf in uploaded:
                path = f"./data/{uf.name}"
                with open(path, "wb") as f:
                    f.write(uf.getbuffer())
                with st.spinner(f"Processing {uf.name}..."):
                    chunks = process_pdf(path) if uf.name.endswith(".pdf") else process_text_file(path)
                    all_chunks.extend(chunks)

            if all_chunks:
                with st.spinner("Saving to vector store..."):
                    vs.add_documents(all_chunks)
                st.success(f"✅ Indexed {len(all_chunks)} chunks")
                st.rerun()

    st.markdown("---")
    if st.button("🗑️ Clear Conversation"):
        st.session_state.history = []
        st.session_state.display = []
        st.session_state.engine = None
        st.rerun()


# ── Hero header ───────────────────────────────────────────────────────────────
api_ok = bool(GEMINI_API_KEY)
docs_ok = doc_count > 0

status_chips = ""
if api_ok:
    status_chips += '<span class="stat-chip green">● Gemini connected</span>'
else:
    status_chips += '<span class="stat-chip grey">○ API key missing</span>'

if docs_ok:
    status_chips += f'<span class="stat-chip">{doc_count} chunks indexed</span>'
else:
    status_chips += '<span class="stat-chip grey">No documents</span>'

st.markdown(f"""
<div class="hero">
    <p class="hero-title">🤖 <span>{COMPANY_INFO['name']}</span> Support</p>
    <p class="hero-sub">Ask questions from your documentation &nbsp;•&nbsp; Create support tickets &nbsp;•&nbsp; Get instant answers</p>
    <div class="stats-row">{status_chips}</div>
</div>
""", unsafe_allow_html=True)

# Warning if no docs
if not docs_ok:
    st.warning("**No documents indexed.** Upload PDF/TXT files in the sidebar to enable document search.")

# ── Quick actions ─────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Quick Actions</p>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
quick_msg = None

with c1:
    if st.button("🎫  Create Support Ticket"):
        quick_msg = "I'd like to create a support ticket."
with c2:
    if st.button("❓  What can you help with?"):
        quick_msg = "What can you help me with?"
with c3:
    if st.button("📞  Contact Information"):
        quick_msg = "What is the company contact information?"
with c4:
    if st.button("📄  List Documents"):
        quick_msg = "What documents are available in the knowledge base?"

st.markdown("---")

# ── Chat area ─────────────────────────────────────────────────────────────────
st.markdown('<p class="section-label">Conversation</p>', unsafe_allow_html=True)

# Welcome message if empty
if not st.session_state.display:
    st.markdown(f"""
    <div style="text-align:center; padding: 48px 0; color: #4d5566;">
        <div style="font-size: 2.5rem; margin-bottom: 12px;">💬</div>
        <p style="font-size: 1rem; color: #6e7681; margin:0;">Ask a question to get started</p>
        <p style="font-size: 0.8rem; color: #484f58; margin: 6px 0 0 0;">I'll search the documentation and answer with sources</p>
    </div>
    """, unsafe_allow_html=True)

# Render chat history
for msg in st.session_state.display:
    icon = "🧑" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=icon):
        st.markdown(msg["content"])

# Handle quick action click
if quick_msg:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(quick_msg)
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            send_message(quick_msg)
            st.markdown(st.session_state.display[-1]["content"])
    st.rerun()

# Chat input
user_input = st.chat_input("Type your message...")
if user_input:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            send_message(user_input)
            st.markdown(st.session_state.display[-1]["content"])
    st.rerun()
