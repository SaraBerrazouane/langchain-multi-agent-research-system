import io
import re
import time
from datetime import datetime
from xml.sax.saxutils import escape

import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from src.pipelines.pipelines import ResearchError, run_research_pipeline


# ----------------------------------------------------------------------------
# Page setup
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Research Desk",
    page_icon="◆",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}
.stApp { background: #f7f8fc; color: #0f172a; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { max-width: 860px; padding-top: 2.5rem; padding-bottom: 4rem; }

/* Hero */
.hero { text-align: center; padding: 1.5rem 0 1.75rem 0; }
.badge {
    display: inline-block; font-size: 12px; font-weight: 600; letter-spacing: .08em;
    text-transform: uppercase; color: #4338ca; background: #eef2ff;
    border: 1px solid #e0e7ff; padding: 6px 14px; border-radius: 999px; margin-bottom: 18px;
}
.hero h1 {
    font-size: 46px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1;
    margin: 0 0 14px 0; color: #0f172a;
}
.hero h1 span {
    background: linear-gradient(90deg, #4338ca, #7c3aed 60%, #db2777);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { font-size: 17px; color: #64748b; margin: 0; }

/* Input */
div[data-testid="stTextInput"] input {
    background: #ffffff; color: #0f172a; border: 1.5px solid #e2e8f0; border-radius: 14px;
    padding: 16px 18px; font-size: 16px; box-shadow: 0 1px 2px rgba(15,23,42,.04);
    transition: border-color .15s, box-shadow .15s;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #6366f1; box-shadow: 0 0 0 4px rgba(99,102,241,.14);
}
div[data-testid="stTextInput"] label { display: none; }
div[data-testid="InputInstructions"] { display: none; }

/* Buttons */
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; font-weight: 600; font-size: 15px; padding: 0.7rem 1.4rem;
    border: 1px solid #e2e8f0; background: #ffffff; color: #0f172a; transition: all .15s;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #6366f1; color: #4338ca;
}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4f46e5, #7c3aed); color: #fff; border: none;
    box-shadow: 0 6px 18px rgba(79,70,229,.28);
}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
    color: #fff; transform: translateY(-1px); box-shadow: 0 10px 24px rgba(79,70,229,.34);
}

/* Progress */
.progress-card {
    background: #fff; border: 1px solid #e8ebf3; border-radius: 18px; padding: 24px 26px;
    box-shadow: 0 8px 30px rgba(15,23,42,.05); margin-top: 8px;
}
.steps { display: flex; gap: 10px; }
.step {
    flex: 1; display: flex; flex-direction: column; align-items: flex-start; gap: 12px;
    padding: 14px 14px 16px 14px; border-radius: 14px; border: 1px solid #eef0f6;
    background: #fafbff; transition: all .2s;
}
.step.active { background: #eef2ff; border-color: #c7d2fe; }
.step.done { background: #f0fdf4; border-color: #bbf7d0; }
.step .title { font-size: 14px; font-weight: 600; color: #94a3b8; }
.step.active .title { color: #3730a3; }
.step.done .title { color: #166534; }
.step .sub { font-size: 12.5px; color: #94a3b8; margin-top: 2px; }
.step.active .sub { color: #6366f1; }
.step.done .sub { color: #16a34a; }

.icon { width: 26px; height: 26px; display: flex; align-items: center; justify-content: center; }
.dot { width: 10px; height: 10px; border-radius: 50%; background: #cbd5e1; }
.spinner {
    width: 22px; height: 22px; border-radius: 50%;
    border: 3px solid #c7d2fe; border-top-color: #4f46e5;
    animation: spin .8s linear infinite;
}
.check {
    width: 22px; height: 22px; border-radius: 50%; background: #22c55e; color: #fff;
    font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: center;
}
@keyframes spin { to { transform: rotate(360deg); } }

.status-line {
    display: flex; align-items: center; gap: 12px; margin-top: 20px; padding-top: 18px;
    border-top: 1px solid #eef0f6; font-size: 15px; color: #334155; font-weight: 500;
}
.status-line .spinner { width: 18px; height: 18px; border-width: 2.5px; flex-shrink: 0; }
.status-line .detail { color: #94a3b8; font-weight: 400; margin-left: 4px; }
.bar { height: 4px; background: #eef0f6; border-radius: 99px; margin-top: 18px; overflow: hidden; }
.bar > div { height: 100%; background: linear-gradient(90deg, #4f46e5, #7c3aed); border-radius: 99px; transition: width .4s; }

/* Result */
.result-head { display: flex; align-items: center; gap: 10px; margin: 6px 0 2px 0; }
.result-head .pill {
    font-size: 12px; font-weight: 600; color: #166534; background: #dcfce7;
    padding: 4px 10px; border-radius: 999px;
}
.result-topic { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin: 6px 0 18px 0; }

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff; border-radius: 16px;
}
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid #e8ebf3; }
.stTabs [data-baseweb="tab"] { font-weight: 600; color: #64748b; padding: 10px 16px; }
.stTabs [aria-selected="true"] { color: #4338ca; }

.source-item {
    display: flex; gap: 12px; align-items: flex-start; padding: 12px 0; border-bottom: 1px solid #f1f3f9;
    font-size: 14px;
}
.source-item:last-child { border-bottom: none; }
.source-num {
    min-width: 24px; height: 24px; border-radius: 8px; background: #eef2ff; color: #4338ca;
    font-weight: 700; font-size: 12px; display: flex; align-items: center; justify-content: center;
}
.source-item a { color: #334155; text-decoration: none; word-break: break-all; }
.source-item a:hover { color: #4338ca; text-decoration: underline; }
.source-tag { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 99px; margin-left: 8px; }
.tag-ok { background: #dcfce7; color: #166534; }
.tag-skip { background: #f1f5f9; color: #64748b; }

.footer { text-align: center; color: #94a3b8; font-size: 13px; margin-top: 3rem; }

@media (max-width: 700px) {
    .steps { flex-direction: column; }
    .hero h1 { font-size: 34px; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Progress UI
# ----------------------------------------------------------------------------
STEPS = [
    ("Sources", "Searching the web", "Looking for resources"),
    ("Reading", "Opening the pages", "Reading the best pages"),
    ("Writing", "Drafting the report", "Writing the report"),
    ("Review", "Checking quality", "Reviewing the report"),
]


def render_progress(slot, active: int, detail: str = "", finished: bool = False):
    """active = index of the running step. finished = every step is done."""
    cards = []
    for i, (title, sub, _) in enumerate(STEPS):
        if finished or i < active:
            cls, icon, caption = "done", '<div class="check">&#10003;</div>', "Done"
        elif i == active:
            cls, icon, caption = "active", '<div class="spinner"></div>', sub
        else:
            cls, icon, caption = "", '<div class="dot"></div>', sub
        cards.append(
            f'<div class="step {cls}"><div class="icon">{icon}</div>'
            f'<div><div class="title">{title}</div><div class="sub">{caption}</div></div></div>'
        )

    pct = 100 if finished else int((active / len(STEPS)) * 100) + 8
    if finished:
        status = '<div class="status-line">All steps completed</div>'
    else:
        label = STEPS[active][2]
        extra = f'<span class="detail">{escape(detail)}</span>' if detail else ""
        status = (
            f'<div class="status-line"><div class="spinner"></div>'
            f'<div>{label}...{extra}</div></div>'
        )

    html = (
        '<div class="progress-card">'
        f'<div class="steps">{"".join(cards)}</div>'
        f'{status}'
        f'<div class="bar"><div style="width:{pct}%"></div></div>'
        '</div>'
    )
    slot.markdown(html, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# PDF export
# ----------------------------------------------------------------------------
_CHAR_MAP = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2022": "-", "\u2026": "...",
    "\u00a0": " ", "\u2192": "->", "\u2264": "<=", "\u2265": ">=",
}


def _clean(text: str) -> str:
    for k, v in _CHAR_MAP.items():
        text = text.replace(k, v)
    # The built-in PDF fonts only cover Latin-1/cp1252 characters.
    return text.encode("cp1252", "ignore").decode("cp1252")


def _inline(text: str) -> str:
    text = escape(_clean(text))
    text = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<i>\1</i>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<link href="\2" color="#4338ca">\1</link>',
        text,
    )
    return text


def build_pdf(topic: str, report: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=_clean(topic),
    )

    ink = colors.HexColor("#0f172a")
    muted = colors.HexColor("#64748b")
    accent = colors.HexColor("#4338ca")

    body = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=16,
                          textColor=colors.HexColor("#1e293b"), alignment=TA_LEFT, spaceAfter=7)
    h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=22,
                        leading=27, textColor=ink, spaceBefore=4, spaceAfter=8)
    h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=15,
                        leading=20, textColor=accent, spaceBefore=14, spaceAfter=6)
    h3 = ParagraphStyle("h3", parent=body, fontName="Helvetica-Bold", fontSize=12,
                        leading=16, textColor=ink, spaceBefore=10, spaceAfter=4)
    meta = ParagraphStyle("meta", parent=body, fontSize=9, textColor=muted, spaceAfter=4)
    cover = ParagraphStyle("cover", parent=h1, fontSize=26, leading=31, spaceAfter=6)

    story = [
        Paragraph("RESEARCH REPORT", ParagraphStyle("k", parent=meta, textColor=accent,
                                                      fontName="Helvetica-Bold")),
        Paragraph(escape(_clean(topic)), cover),
        Paragraph(datetime.now().strftime("%d %B %Y"), meta),
        Spacer(1, 4),
        HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0"), spaceAfter=10),
    ]

    bullets = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            story.append(
                ListFlowable(
                    [ListItem(Paragraph(b, body), leftIndent=14) for b in bullets],
                    bulletType="bullet",
                    bulletColor=accent,
                    start="\u2022",
                    leftIndent=14,
                )
            )
            story.append(Spacer(1, 4))
            bullets = []

    for raw in report.splitlines():
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            flush_bullets()
            continue

        m = re.match(r"^(#{1,6})\s+(.*)", stripped)
        if m:
            flush_bullets()
            level, content = len(m.group(1)), m.group(2)
            style = h1 if level == 1 else h2 if level == 2 else h3
            story.append(Paragraph(_inline(content), style))
            continue

        if re.match(r"^([-*+]|\d+[.)])\s+", stripped):
            bullets.append(_inline(re.sub(r"^([-*+]|\d+[.)])\s+", "", stripped)))
            continue

        if re.match(r"^[-_*]{3,}$", stripped):
            flush_bullets()
            story.append(HRFlowable(width="100%", thickness=0.6,
                                    color=colors.HexColor("#e2e8f0"), spaceBefore=6, spaceAfter=6))
            continue

        if stripped.startswith("|"):
            flush_bullets()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                continue
            story.append(Paragraph("  |  ".join(_inline(c) for c in cells), body))
            continue

        flush_bullets()
        story.append(Paragraph(_inline(stripped), body))

    flush_bullets()

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(muted)
        canvas.drawString(22 * mm, 12 * mm, _clean(topic)[:70])
        canvas.drawRightString(A4[0] - 22 * mm, 12 * mm, f"Page {d.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s[:50] or "report"


# ----------------------------------------------------------------------------
# Layout
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
div[data-testid="stForm"] { border: none; padding: 0; background: transparent; }
</style>
<div class="hero">
  <div class="badge">Research Desk</div>
  <h1>Turn any topic into a <span>sourced report</span></h1>
  <p>Enter a subject. Get a structured, reviewed report you can download as PDF.</p>
</div>
""",
    unsafe_allow_html=True,
)

if "state" not in st.session_state:
    st.session_state.state = None

# A form makes Enter submit the topic, and the value is read directly from the widget.
with st.form("research_form", clear_on_submit=False):
    col_in, col_btn = st.columns([5, 1.25], vertical_alignment="bottom")
    with col_in:
        topic_value = st.text_input(
            "Topic",
            placeholder="e.g. Self-supervised learning for medical imaging",
            label_visibility="collapsed",
        )
    with col_btn:
        submitted = st.form_submit_button("Research", type="primary", use_container_width=True)

progress_slot = st.empty()

if submitted:
    st.session_state.state = None
    try:
        result = run_research_pipeline(
            topic_value,
            on_progress=lambda step, detail="": render_progress(progress_slot, step, detail),
        )
        render_progress(progress_slot, len(STEPS) - 1, finished=True)
        time.sleep(0.6)
        st.session_state.state = result
    except ResearchError as e:
        st.warning(str(e))
    except Exception as e:
        st.error(f"Something went wrong while generating the report.\n\n{e}")
    finally:
        progress_slot.empty()

# Show the result
state = st.session_state.state
if state:
    n_sources = len(state.get("scraped_urls", []))
    st.markdown(
        f'<div class="result-head"><span class="pill">Report ready</span>'
        f'<span style="color:#94a3b8;font-size:13px;">{n_sources} page'
        f'{"s" if n_sources != 1 else ""} read</span></div>'
        f'<div class="result-topic">{escape(state["topic"])}</div>',
        unsafe_allow_html=True,
    )

    pdf_bytes = build_pdf(state["topic"], state["report"])
    c1, c2, _ = st.columns([1.3, 1.3, 2.4])
    with c1:
        st.download_button(
            "Download PDF",
            data=pdf_bytes,
            file_name=f"{slugify(state['topic'])}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "Download Markdown",
            data=state["report"].encode("utf-8"),
            file_name=f"{slugify(state['topic'])}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.write("")
    tab_report, tab_review, tab_sources = st.tabs(["Report", "Review", "Sources"])

    with tab_report:
        with st.container(border=True):
            st.markdown(state["report"])

    with tab_review:
        with st.container(border=True):
            st.markdown(state["feedback"])

    with tab_sources:
        with st.container(border=True):
            rows = []
            read = state.get("scraped_urls", [])
            for i, u in enumerate(read, 1):
                rows.append(
                    f'<div class="source-item"><div class="source-num">{i}</div>'
                    f'<div><a href="{escape(u)}" target="_blank">{escape(u)}</a>'
                    f'<span class="source-tag tag-ok">Read</span></div></div>'
                )
            for j, u in enumerate(state.get("failed_urls", []), len(read) + 1):
                rows.append(
                    f'<div class="source-item"><div class="source-num">{j}</div>'
                    f'<div><a href="{escape(u)}" target="_blank">{escape(u)}</a>'
                    f'<span class="source-tag tag-skip">Skipped</span></div></div>'
                )
            if rows:
                st.markdown("".join(rows), unsafe_allow_html=True)
            else:
                st.markdown("No pages could be opened. The report is based on the search results.")

st.markdown('<div class="footer">Search, read, write, review.</div>', unsafe_allow_html=True)