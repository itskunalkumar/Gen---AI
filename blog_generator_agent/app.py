import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from langgraph.types import Command

from graph import build_blog_graph

load_dotenv()

st.set_page_config(
    page_title="NOVA | AI Blog Studio",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------------------
# Premium animated UI: CSS only (no extra frontend packages required)
# -------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
        --ink: #eef2ff;
        --muted: #aab4d0;
        --violet: #9b8cff;
        --cyan: #6ee7f9;
        --panel: rgba(17, 22, 44, .72);
        --line: rgba(177, 190, 255, .16);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        color: var(--ink);
        background:
            radial-gradient(ellipse at 12% 8%, rgba(91, 67, 190, .28), transparent 34%),
            radial-gradient(ellipse at 88% 18%, rgba(18, 160, 190, .17), transparent 30%),
            linear-gradient(135deg, #080b18 0%, #10152b 48%, #090e1d 100%);
        background-attachment: fixed;
    }

    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(15, 19, 39, .98), rgba(9, 13, 29, .98));
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.5rem; }

    .block-container {
        max-width: 1320px;
        padding-top: 2.1rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, .hero-title, .brand {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.035em;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.15rem 2.2rem;
        border: 1px solid rgba(190, 197, 255, .22);
        border-radius: 28px;
        background:
            linear-gradient(120deg, rgba(105, 83, 218, .23), rgba(25, 173, 196, .10)),
            rgba(18, 24, 48, .68);
        box-shadow: 0 24px 80px rgba(0,0,0,.30), inset 0 1px rgba(255,255,255,.10);
        backdrop-filter: blur(18px);
        transform-style: preserve-3d;
        animation: riseIn .8s ease both;
    }
    .hero:before, .hero:after {
        content: "";
        position: absolute;
        border-radius: 50%;
        pointer-events: none;
        filter: blur(1px);
    }
    .hero:before {
        width: 260px; height: 260px; right: 7%; top: -145px;
        background: radial-gradient(circle, rgba(110,231,249,.30), rgba(110,231,249,0) 68%);
        animation: floatOrb 8s ease-in-out infinite;
    }
    .hero:after {
        width: 220px; height: 220px; right: 25%; bottom: -170px;
        background: radial-gradient(circle, rgba(155,140,255,.34), rgba(155,140,255,0) 70%);
        animation: floatOrb 10s ease-in-out infinite reverse;
    }
    .hero-kicker {
        color: #9cecf7; font-size: .76rem; font-weight: 700;
        text-transform: uppercase; letter-spacing: .18em;
    }
    .hero-title {
        color: #fff; font-size: clamp(2rem, 4vw, 3.25rem);
        line-height: 1.05; font-weight: 700; margin: .6rem 0 .7rem;
        text-shadow: 0 4px 30px rgba(155,140,255,.22);
    }
    .hero-copy { color: #bac5e2; font-size: 1rem; max-width: 680px; }
    .hero-chip {
        display: inline-block; margin-top: 1.15rem; margin-right: .45rem;
        padding: .42rem .78rem; border-radius: 999px;
        color: #dce6ff; font-size: .75rem; font-weight: 600;
        border: 1px solid rgba(190,200,255,.22);
        background: rgba(255,255,255,.06);
    }

    .glass-card {
        border: 1px solid var(--line);
        background: var(--panel);
        border-radius: 22px;
        padding: 1.25rem 1.35rem;
        box-shadow: 0 16px 42px rgba(0,0,0,.20), inset 0 1px rgba(255,255,255,.06);
        backdrop-filter: blur(16px);
        transition: transform .28s ease, border-color .28s ease, box-shadow .28s ease;
        animation: riseIn .55s ease both;
    }
    .glass-card:hover {
        transform: translateY(-5px) perspective(900px) rotateX(1deg);
        border-color: rgba(155,140,255,.48);
        box-shadow: 0 24px 55px rgba(0,0,0,.30), 0 0 26px rgba(117,102,255,.10);
    }
    .metric-label { color: var(--muted); font-size: .76rem; text-transform: uppercase; letter-spacing: .12em; }
    .metric-value { color: #fff; font: 700 1.5rem 'Space Grotesk', sans-serif; margin-top: .25rem; }
    .metric-note { color: #8e9ab9; font-size: .78rem; margin-top: .25rem; }

    .section-eyebrow {
        color: #8de8f3; font-size: .72rem; font-weight: 700;
        text-transform: uppercase; letter-spacing: .16em; margin-bottom: .25rem;
    }
    .stage-wrap {
        display: flex; align-items: center; gap: .55rem; flex-wrap: wrap;
        padding: 1rem 1.1rem; margin: 1rem 0 1.3rem;
        border: 1px solid var(--line); border-radius: 18px;
        background: rgba(12, 17, 36, .60);
    }
    .stage {
        display: flex; align-items: center; gap: .45rem;
        color: #7885a8; font-size: .78rem; font-weight: 600;
        padding: .45rem .68rem; border-radius: 999px;
        border: 1px solid transparent;
    }
    .stage.active {
        color: #fff; border-color: rgba(110,231,249,.38);
        background: linear-gradient(90deg, rgba(110,231,249,.13), rgba(155,140,255,.18));
        box-shadow: 0 0 22px rgba(110,231,249,.10);
        animation: pulseGlow 2.2s ease-in-out infinite;
    }
    .stage.done { color: #9be8cb; background: rgba(74,222,160,.08); }
    .stage-dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
    .stage-arrow { color: #536080; }

    .status-pill {
        display: inline-flex; align-items: center; gap: .45rem;
        padding: .45rem .75rem; border-radius: 999px;
        color: #baf7e1; border: 1px solid rgba(74,222,160,.26);
        background: rgba(74,222,160,.09); font-size: .78rem; font-weight: 700;
    }
    .status-pulse {
        width: 7px; height: 7px; border-radius: 50%; background: #6ee7b7;
        box-shadow: 0 0 0 0 rgba(110,231,183,.65);
        animation: ping 1.8s infinite;
    }

    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
        border-radius: 12px !important;
        border: 1px solid rgba(171,160,255,.38) !important;
        color: #fff !important;
        background: linear-gradient(105deg, #6957d9, #477fba) !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 24px rgba(87,77,190,.22);
        transition: transform .2s ease, box-shadow .2s ease, filter .2s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-2px);
        filter: brightness(1.12);
        box-shadow: 0 13px 30px rgba(87,77,190,.34);
    }
    .stTextInput input, .stTextArea textarea {
        background: rgba(9,14,31,.78) !important;
        color: #f2f4ff !important;
        border: 1px solid rgba(177,190,255,.22) !important;
        border-radius: 12px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: rgba(110,231,249,.65) !important;
        box-shadow: 0 0 0 2px rgba(110,231,249,.10) !important;
    }
    div[data-testid="stMarkdownContainer"] p { color: #dce3f7; }
    [data-testid="stExpander"] {
        border: 1px solid var(--line); border-radius: 16px;
        background: rgba(15,20,40,.55);
    }
    .stRadio label { color: #dce3f7 !important; }

    @keyframes riseIn {
        from { opacity: 0; transform: translateY(18px) scale(.985); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes floatOrb {
        0%,100% { transform: translate3d(0,0,0) scale(1); }
        50% { transform: translate3d(-22px,18px,0) scale(1.12); }
    }
    @keyframes pulseGlow {
        0%,100% { box-shadow: 0 0 12px rgba(110,231,249,.07); }
        50% { box-shadow: 0 0 24px rgba(110,231,249,.20); }
    }
    @keyframes ping {
        0% { box-shadow: 0 0 0 0 rgba(110,231,183,.55); }
        70% { box-shadow: 0 0 0 8px rgba(110,231,183,0); }
        100% { box-shadow: 0 0 0 0 rgba(110,231,183,0); }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation: none !important; transition: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------------------------
# Header
# -------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">NOVA · Multi-agent writing workspace</div>
        <div class="hero-title">Turn an idea into<br>an exceptional blog.</div>
        <div class="hero-copy">
            Your AI research, writing and editing team — with you in control
            at every important decision.
        </div>
        <span class="hero-chip">✦ Groq-powered</span>
        <span class="hero-chip">◈ LangGraph workflow</span>
        <span class="hero-chip">◎ Human review</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.write("")

# -------------------------------------------------------------------
# Configuration and session state
# -------------------------------------------------------------------
if not os.getenv("GROQ_API_KEY"):
    st.error("GROQ_API_KEY nahi mili. Project folder mein .env file banao aur GROQ_API_KEY=your_key add karo.")
    st.stop()

if "blog_graph" not in st.session_state:
    st.session_state.blog_graph = build_blog_graph()
if "workflow_config" not in st.session_state:
    st.session_state.workflow_config = None
if "workflow_active" not in st.session_state:
    st.session_state.workflow_active = False


def get_snapshot():
    return st.session_state.blog_graph.get_state(st.session_state.workflow_config)


def resume_workflow(action: str, feedback: str):
    graph = st.session_state.blog_graph
    config = st.session_state.workflow_config
    graph.invoke(
        Command(resume={"action": action, "feedback": feedback.strip()}),
        config=config,
    )


def render_stage_tracker(active_stage: str):
    stages = [
        ("Research", "researcher_review"),
        ("Writing", "draft_review"),
        ("Editing", "complete"),
    ]
    active_index = next(
        (i for i, (_, key) in enumerate(stages) if key == active_stage),
        0,
    )
    if active_stage == "complete":
        active_index = 2

    html = '<div class="stage-wrap">'
    for i, (label, key) in enumerate(stages):
        if active_stage == "complete" or i < active_index:
            css = "stage done"
            symbol = "✓"
        elif i == active_index:
            css = "stage active"
            symbol = "●"
        else:
            css = "stage"
            symbol = "○"
        html += f'<div class="{css}"><span class="stage-dot"></span>{symbol} {label}</div>'
        if i < len(stages) - 1:
            html += '<span class="stage-arrow">➜</span>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


# -------------------------------------------------------------------
# Sidebar: start a workflow
# -------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ✦ Studio controls")
    st.caption("Start a new article workflow")

    with st.form("new_blog_form"):
        topic = st.text_input(
            "Blog topic",
            placeholder="e.g. What is Generative AI?",
        )
        audience = st.text_input(
            "Target audience",
            value="Beginners",
            placeholder="e.g. AI developers, students",
        )
        start_clicked = st.form_submit_button(
            "✦ Generate research",
            type="primary",
            use_container_width=True,
        )

    if start_clicked:
        if not topic.strip() or not audience.strip():
            st.warning("Topic aur target audience dono enter karo.")
        else:
            config = {"configurable": {"thread_id": str(uuid.uuid4())}}
            st.session_state.workflow_config = config
            st.session_state.workflow_active = True
            try:
                with st.spinner("✦ Researcher Agent is preparing your outline..."):
                    st.session_state.blog_graph.invoke(
                        {"topic": topic.strip(), "audience": audience.strip()},
                        config=config,
                    )
                st.rerun()
            except Exception as exc:
                st.session_state.workflow_active = False
                st.error(f"Workflow start failed: {exc}")

    st.divider()
    st.markdown("**Your AI team**")
    st.markdown("🔎 Researcher · 📝 Writer · ✨ Editor")
    st.caption("Every new blog gets its own workflow thread.")

    if st.session_state.workflow_active:
        if st.button("＋ Start another blog", use_container_width=True):
            st.session_state.workflow_config = None
            st.session_state.workflow_active = False
            st.rerun()

# -------------------------------------------------------------------
# Main workspace
# -------------------------------------------------------------------
if not st.session_state.workflow_active:
    st.markdown(
        """
        <div class="glass-card">
            <div class="section-eyebrow">Your creative workspace</div>
            <h2 style="color:#fff;margin:.25rem 0 .5rem;">Ready when you are.</h2>
            <p style="color:#aab4d0;margin:0;">
                Add a topic and audience in the Studio controls. NOVA will research,
                draft and polish your blog while asking for your approval at each stage.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    snapshot = get_snapshot()
    values = snapshot.values or {}
    interrupts = snapshot.interrupts

    st.markdown('<div class="section-eyebrow">Active workspace</div>', unsafe_allow_html=True)
    st.markdown(f"### {values.get('topic', 'Untitled blog')}")
    st.caption(f"Written for: {values.get('audience', '')}")

    if interrupts:
        payload = interrupts[0].value
        stage = payload.get("state", "")
    else:
        stage = "complete" if values.get("final_blog") else "researcher_review"

    render_stage_tracker(stage)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            '<div class="glass-card"><div class="metric-label">AI agents</div>'
            '<div class="metric-value">03</div><div class="metric-note">Research · Write · Edit</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            '<div class="glass-card"><div class="metric-label">Draft revisions</div>'
            f'<div class="metric-value">{values.get("revision_count", 0)}</div>'
            '<div class="metric-note">Writer feedback cycles</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        status_text = "Awaiting your review" if interrupts else ("Completed" if values.get("final_blog") else "Processing")
        st.markdown(
            '<div class="glass-card"><div class="metric-label">Workflow status</div>'
            f'<div class="metric-value" style="font-size:1.15rem;">{status_text}</div>'
            '<div class="metric-note">Human-in-the-loop control</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    if interrupts:
        payload = interrupts[0].value
        stage = payload.get("state", "")

        if stage == "researcher_review":
            st.markdown('<div class="section-eyebrow">Phase 01 · Research lab</div>', unsafe_allow_html=True)
            st.markdown("## 🔎 Review the research")
            st.markdown(
                '<div class="status-pill"><span class="status-pulse"></span> Research outline ready</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(payload.get("research", ""))

            st.write("")
            with st.form("research_review_form"):
                st.markdown("#### Your decision")
                choice = st.radio(
                    "Choose how to proceed",
                    ["Approve and continue", "Request changes"],
                    horizontal=True,
                )
                feedback = st.text_area(
                    "Feedback for Researcher Agent",
                    placeholder="Example: Explain the architecture in more detail and add practical examples.",
                )
                submitted = st.form_submit_button("Submit research review  →", type="primary")

            if submitted:
                if choice == "Request changes" and not feedback.strip():
                    st.warning("Revision ke liye feedback enter karo.")
                else:
                    action = "approve" if choice == "Approve and continue" else "revise"
                    try:
                        with st.spinner("Updating the research workflow..."):
                            resume_workflow(action, feedback)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not resume workflow: {exc}")

        elif stage == "draft_review":
            st.markdown('<div class="section-eyebrow">Phase 02 · Writing studio</div>', unsafe_allow_html=True)
            st.markdown("## 📝 Review your blog draft")
            st.markdown(
                '<div class="status-pill"><span class="status-pulse"></span> Draft ready for feedback</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(payload.get("draft", ""))

            st.write("")
            with st.form("draft_review_form"):
                st.markdown("#### Your decision")
                choice = st.radio(
                    "Choose how to proceed",
                    ["Approve and send to editor", "Request changes"],
                    horizontal=True,
                )
                feedback = st.text_area(
                    "Feedback for Writer Agent",
                    placeholder="Example: Simplify the language, add coding examples and improve the introduction.",
                )
                submitted = st.form_submit_button("Submit draft review  →", type="primary")

            if submitted:
                if choice == "Request changes" and not feedback.strip():
                    st.warning("Revision ke liye feedback enter karo.")
                else:
                    action = "approve" if choice == "Approve and send to editor" else "revise"
                    try:
                        with st.spinner("Updating your blog draft..."):
                            resume_workflow(action, feedback)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not resume workflow: {exc}")
        else:
            st.warning(f"Unknown review stage: {stage}")
            st.json(payload)

    else:
        final_blog = values.get("final_blog", "")
        if final_blog:
            st.markdown('<div class="section-eyebrow">Phase 03 · Final publication</div>', unsafe_allow_html=True)
            st.markdown("## ✨ Your polished blog is ready")
            st.markdown(
                '<div class="status-pill"><span class="status-pulse"></span> Workflow completed</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(final_blog)

            st.download_button(
                "⬇ Download final blog (.md)",
                final_blog,
                file_name="final_blog.md",
                mime="text/markdown",
            )
        else:
            st.info("Workflow paused without a pending review or final blog. Check graph state/logs.")

    with st.expander("⚙ View workflow state (debugging)"):
        st.json(values)

st.markdown(
    """
    <div style="text-align:center;color:#687696;font-size:.76rem;padding:2.5rem 0 0;">
        NOVA AI BLOG STUDIO · Built with Streamlit + LangGraph + Groq
    </div>
    """,
    unsafe_allow_html=True,
)
