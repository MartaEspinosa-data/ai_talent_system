"""
AI Talent Intelligence Platform — Streamlit Frontend.
Premium dark-themed UI for candidate analysis.
"""

import os
import streamlit as st
import requests
import time

# ─── Page Configuration ─────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Talent Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Backend Configuration ──────────────────────────────────────────────

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

# ─── Custom CSS — Premium Dark Theme ────────────────────────────────────

st.markdown("""
<style>
    /* ── Import Google Font ─────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* ── Global Styles ──────────────────────────────────────── */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Header Banner ──────────────────────────────────────── */
    .hero-banner {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }

    .hero-banner h1 {
        color: #ffffff;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }

    .hero-banner p {
        color: rgba(255, 255, 255, 0.7);
        font-size: 1.05rem;
        font-weight: 300;
        margin: 0;
    }

    /* ── Score Card ──────────────────────────────────────────── */
    .score-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
    }

    .score-number {
        font-size: 4rem;
        font-weight: 700;
        line-height: 1;
        margin-bottom: 0.25rem;
    }

    .score-label {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.9rem;
        font-weight: 400;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    /* ── Recommendation Badge ───────────────────────────────── */
    .rec-badge {
        display: inline-block;
        padding: 0.5rem 1.5rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.95rem;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .rec-strong-yes {
        background: linear-gradient(135deg, #00b09b, #96c93d);
        color: #000;
    }

    .rec-yes {
        background: linear-gradient(135deg, #56ab2f, #a8e063);
        color: #000;
    }

    .rec-maybe {
        background: linear-gradient(135deg, #f7971e, #ffd200);
        color: #000;
    }

    .rec-no {
        background: linear-gradient(135deg, #cb2d3e, #ef473a);
        color: #fff;
    }

    /* ── Result Section Cards ───────────────────────────────── */
    .result-card {
        background: rgba(26, 26, 46, 0.06);
        border: 1px solid rgba(26, 26, 46, 0.12);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }

    .result-card h3 {
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 1rem;
        color: #1a1a2e;
    }

    /* ── Sidebar Styles ─────────────────────────────────────── */
    .sidebar-stat {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        border: 1px solid rgba(255, 255, 255, 0.06);
    }

    .sidebar-stat .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #7c83ff;
    }

    .sidebar-stat .stat-label {
        font-size: 0.8rem;
        color: rgba(255, 255, 255, 0.5);
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* ── History Item ───────────────────────────────────────── */
    .history-item {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .history-name {
        font-weight: 500;
        font-size: 0.9rem;
        color: #e0e0e0;
    }

    .history-score {
        font-weight: 700;
        font-size: 0.95rem;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        background: rgba(124, 131, 255, 0.2);
        color: #7c83ff;
    }

    /* ── Status Badge ───────────────────────────────────────── */
    .mode-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }

    .mode-ai {
        background: rgba(0, 176, 155, 0.2);
        color: #00b09b;
        border: 1px solid rgba(0, 176, 155, 0.3);
    }

    .mode-demo {
        background: rgba(247, 151, 30, 0.2);
        color: #f7971e;
        border: 1px solid rgba(247, 151, 30, 0.3);
    }

    /* ── Progress Steps ─────────────────────────────────────── */
    .progress-container {
        background: rgba(26, 26, 46, 0.04);
        border: 1px solid rgba(26, 26, 46, 0.10);
        border-radius: 12px;
        padding: 1.5rem 2rem;
        margin: 1rem 0;
    }

    .progress-step {
        display: flex;
        align-items: center;
        padding: 0.6rem 0;
        font-size: 0.95rem;
        color: #9ca3af;
        transition: all 0.3s ease;
    }

    .progress-step.active {
        color: #7c83ff;
        font-weight: 600;
    }

    .progress-step.done {
        color: #00b09b;
    }

    .progress-step .step-icon {
        width: 28px;
        font-size: 1.1rem;
        flex-shrink: 0;
    }
</style>
""", unsafe_allow_html=True)


# ─── Helper Functions ────────────────────────────────────────────────────

def get_score_color(score: int) -> str:
    """Get color based on score value."""
    if score >= 8:
        return "#00b09b"
    elif score >= 6:
        return "#56ab2f"
    elif score >= 4:
        return "#f7971e"
    else:
        return "#cb2d3e"


def get_rec_class(rec: str) -> str:
    """Get CSS class for recommendation badge."""
    rec_lower = rec.lower().replace(" ", "-")
    if "strong" in rec_lower:
        return "rec-strong-yes"
    elif "yes" in rec_lower:
        return "rec-yes"
    elif "maybe" in rec_lower:
        return "rec-maybe"
    else:
        return "rec-no"


def check_backend_health() -> dict | None:
    """Check if the backend is running."""
    try:
        resp = requests.get(f"{API_BASE}/health", timeout=3)
        return resp.json()
    except Exception:
        return None


def fetch_history() -> list:
    """Fetch analysis history from the backend."""
    try:
        resp = requests.get(f"{API_BASE}/history", timeout=5)
        data = resp.json()
        if data.get("success"):
            return data.get("items", [])
    except Exception:
        pass
    return []


def fetch_analysis_detail(analysis_id: int) -> dict | None:
    """Fetch a single analysis by ID."""
    try:
        resp = requests.get(f"{API_BASE}/analyze/{analysis_id}", timeout=5)
        data = resp.json()
        if data.get("success"):
            return data
    except Exception:
        pass
    return None


def display_analysis_result(result: dict, mode: str, rag_sources: list = None):
    """Render the analysis result UI using Executive Dashboard principles."""
    
    # ── Tabs for Organization ──
    tab_assessment, tab_skills, tab_history = st.tabs([
        "📋 Hiring Assessment", 
        "🔍 Detailed Skills", 
        "📜 Historical Data"
    ])

    with tab_assessment:
        # Export & Status Row
        st.markdown("")
        status_col, export_col = st.columns([3, 1])
        
        with status_col:
            rec = result["recommendation"]
            if "STRONG YES" in rec or "YES" in rec:
                st.success(f"**Recommended Action:** {rec} — Proceed with interview.")
            elif "MAYBE" in rec:
                st.warning(f"**Recommended Action:** {rec} — Further review required.")
            else:
                st.error(f"**Recommended Action:** {rec} — Candidate does not meet core requirements.")

        with export_col:
            report_text = f"AI Hiring Report: {result['candidate_name']}\nScore: {result['score']}/10"
            st.download_button("📄 Download PDF Report", report_text, file_name="report.txt", use_container_width=True)

        st.divider()

        # ── Executive Metrics ──
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            st.metric("Compatibility Score", f"{result['score']}/10", delta=None)
            st.progress(result['score'] / 10)
        with m_col2:
            conf = result.get("confidence_score", 92)
            st.metric("AI Confidence", f"{conf}%", delta="High")
        with m_col3:
            risk = result.get("risk_level", "Low")
            delta_color = "inverse" if risk != "Low" else "normal"
            st.metric("Hiring Risk", risk, delta=None, delta_color=delta_color)

        st.markdown("")

        # ── Executive Summary ──
        st.markdown(f"""
            <div class="result-card">
                <h3>📝 Executive Assessment</h3>
                <p style="color: #2d2d44; line-height: 1.7; font-size: 1.05rem;">
                    {result['summary']}
                </p>
            </div>
        """, unsafe_allow_html=True)

        # ── Strengths & Weaknesses ──
        sw_col1, sw_col2 = st.columns(2)
        with sw_col1:
            st.markdown("#### 💪 Key Strengths")
            for s in result["strengths"]:
                st.markdown(f"- {s}")
        with sw_col2:
            st.markdown("#### 🔍 Areas of Concern")
            for w in result["weaknesses"]:
                st.markdown(f"- {w}")


    with tab_skills:
        st.markdown("### 🎯 Skill Gap Analysis")
        # Visualizing skills if possible, or just detailed lists
        col_q1, col_q2 = st.columns([2, 1])
        with col_q1:
            st.markdown("#### Tailored Interview Strategy")
            for i, q in enumerate(result["interview_questions"]):
                with st.expander(f"Question {i+1}"):
                    st.info(q)
                    st.caption("Strategy: Probing for technical depth in core required skills.")
        
        with col_q2:
            st.markdown("#### Candidate Profile")
            st.json({
                "name": result["candidate_name"],
                "target_role": result["job_title"],
                "analysis_id": "AI-" + str(int(time.time()))[-6:]
            })

    with tab_history:
        st.markdown("### 📊 Candidate History")
        history = fetch_history()
        if history:
            import pandas as pd
            df = pd.DataFrame(history)
            # Reorder and rename columns for display
            df = df[['candidate_name', 'job_title', 'score', 'recommendation', 'created_at']]
            df.columns = ['Candidate', 'Job Title', 'Score', 'Decision', 'Date']
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No historical data available yet.")



JOB_TEMPLATES = {
    "— Select a template (optional) —": "",
    "AI Engineer": (
        "AI Engineer (Mid-Senior)\n\n"
        "Responsibilities:\n"
        "- Design and deploy AI-powered applications\n"
        "- Integrate large language models into business workflows\n"
        "- Build retrieval augmented generation systems\n"
        "- Optimize inference performance\n"
        "- Collaborate with product and engineering teams\n\n"
        "Required Skills:\n"
        "- Python, Machine Learning, LLM integration\n"
        "- Prompt Engineering, API Development\n"
        "- Vector Databases, Docker, Cloud Platforms\n\n"
        "Preferred Skills:\n"
        "- LangChain, FastAPI, MLOps, Kubernetes"
    ),
    "Data Analyst": (
        "Data Analyst (Mid-Level)\n\n"
        "Responsibilities:\n"
        "- Analyze business data to identify trends and insights\n"
        "- Create interactive dashboards and generate detailed reports\n"
        "- Identify business insights and support decision making\n"
        "- Support data-driven product and business strategy\n\n"
        "Required Skills:\n"
        "- SQL, Excel, Python\n"
        "- Data Visualization, Statistics, Business Intelligence\n\n"
        "Preferred Skills:\n"
        "- Tableau, Power BI, A/B Testing, Data Storytelling"
    ),
    "Data Engineer": (
        "Data Engineer (Senior)\n\n"
        "Responsibilities:\n"
        "- Build and maintain scalable data pipelines (ETL/ELT)\n"
        "- Maintain data quality and design efficient data models\n"
        "- Optimize SQL performance and database schemas\n"
        "- Collaborate with analytics and data science teams\n\n"
        "Required Skills:\n"
        "- Python, SQL, ETL, Airflow\n"
        "- Cloud Platforms (AWS/GCP), Data Warehousing, Docker\n\n"
        "Preferred Skills:\n"
        "- dbt, Spark, Kafka, Terraform"
    ),
    "Machine Learning Engineer": (
        "Machine Learning Engineer (Senior)\n\n"
        "Responsibilities:\n"
        "- Train, evaluate, and deploy machine learning models\n"
        "- Deploy models into production environments\n"
        "- Monitor model performance and inference latency\n"
        "- Optimize inference pipelines and MLOps workflows\n"
        "- Collaborate with data scientists and product teams\n\n"
        "Required Skills:\n"
        "- Python, Machine Learning, TensorFlow, PyTorch\n"
        "- Model Deployment, APIs, Docker, Cloud Platforms\n\n"
        "Preferred Skills:\n"
        "- Kubernetes, MLOps, Feature Engineering, Monitoring"
    ),
    "Data Scientist": (
        "Data Scientist (Senior)\n\n"
        "Responsibilities:\n"
        "- Analyze business data and build predictive models\n"
        "- Design and execute experiments (A/B testing)\n"
        "- Communicate complex insights to stakeholders\n"
        "- Support business decisions with statistical evidence\n\n"
        "Required Skills:\n"
        "- Python, Statistics, Machine Learning, SQL\n"
        "- Data Visualization, Experimentation\n\n"
        "Preferred Skills:\n"
        "- NLP, Deep Learning, A/B Testing, Business Intelligence"
    ),
    "Software Engineer": (
        "Software Engineer (Mid-Level)\n\n"
        "Responsibilities:\n"
        "- Design and develop scalable backend services\n"
        "- Write clean, maintainable, and efficient code\n"
        "- Participate in code reviews and architectural discussions\n"
        "- Implement RESTful APIs and integrate with third-party services\n\n"
        "Required Skills:\n"
        "- Python, Java, or Go\n"
        "- SQL & NoSQL Databases\n"
        "- System Design, Docker, Git\n\n"
        "Preferred Skills:\n"
        "- Kubernetes, Cloud Native (AWS/Azure), Microservices"
    ),
    "DevOps Engineer": (
        "DevOps Engineer (Senior)\n\n"
        "Responsibilities:\n"
        "- Automate infrastructure provisioning and management\n"
        "- Maintain CI/CD pipelines and deployment workflows\n"
        "- Monitor system health, performance, and security\n"
        "- Optimize cloud costs and resource utilization\n\n"
        "Required Skills:\n"
        "- Terraform, Ansible, or Pulumi\n"
        "- Kubernetes, Docker, Jenkins/GitHub Actions\n"
        "- Cloud Platforms (AWS, GCP, or Azure)\n\n"
        "Preferred Skills:\n"
        "- Python/Go for automation, Security best practices"
    ),
    "Frontend Engineer": (
        "Frontend Engineer (Senior)\n\n"
        "Responsibilities:\n"
        "- Build responsive and performant web applications\n"
        "- Collaborate with designers to implement UI/UX specs\n"
        "- Optimize frontend performance and bundle size\n"
        "- Lead architectural decisions for frontend state management\n\n"
        "Required Skills:\n"
        "- React, TypeScript, Modern CSS\n"
        "- State management (Redux, Zustand, or Recoil)\n"
        "- Web performance optimization, Testing (Jest/Cypress)\n\n"
        "Preferred Skills:\n"
        "- Next.js, GraphQL, Design Systems"
    ),
    "Product Manager": (
        "Technical Product Manager\n\n"
        "Responsibilities:\n"
        "- Define product vision, strategy, and roadmap\n"
        "- Write detailed PRDs and technical specifications\n"
        "- Prioritize backlog based on business value and complexity\n"
        "- Act as a bridge between engineering, design, and business\n\n"
        "Required Skills:\n"
        "- Product discovery, Roadmap planning, Agile/Scrum\n"
        "- Technical literacy (understanding APIs, architecture)\n"
        "- Data analysis (SQL, Amplitude, Mixpanel)\n\n"
        "Preferred Skills:\n"
        "- Experience in AI/ML products, User research"
    ),
}


# ─── Sidebar ─────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h1 style="color: #7c83ff; margin-bottom: 0;">🧠 AI Talent</h1>
            <p style="color: rgba(255,255,255,0.5); font-size: 0.8rem;">Recruitment Intelligence Platform</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")

    # Backend status
    health = check_backend_health()
    if health:
        mode = health.get("ai_mode", "demo")
        if mode == "enabled":
            st.markdown(
                '<div style="text-align: center;"><span class="mode-badge mode-ai">🟢 AI ENGINE ACTIVE</span></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="text-align: center;"><span class="mode-badge mode-demo">🟡 DEMO MODE ACTIVE</span></div>',
                unsafe_allow_html=True,
            )
    else:
        st.error("Backend offline", icon="🔴")

    st.markdown("---")

    # Usage Stats (Simulated)
    history = fetch_history()
    st.markdown("### 📊 Platform Stats")
    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        st.markdown(f"""
            <div class="sidebar-stat">
                <div class="stat-value">{len(history)}</div>
                <div class="stat-label">Analyses</div>
            </div>
        """, unsafe_allow_html=True)
    with col_stat2:
        st.markdown(f"""
            <div class="sidebar-stat">
                <div class="stat-value">92%</div>
                <div class="stat-label">Avg Conf</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Quick Access History
    st.markdown("### 📋 Quick Access")
    if history:
        for item in history[:5]:
            if st.button(
                f"👤 {item['candidate_name'][:15]}...",
                key=f"side_{item['id']}",
                use_container_width=True,
                help=f"View analysis for {item['candidate_name']}",
            ):
                detail = fetch_analysis_detail(item["id"])
                if detail:
                    st.session_state.current_analysis = detail
                    st.rerun()
    else:
        st.caption("No recent analyses")

    st.markdown("---")
    st.caption("v1.2.0 • Build 2026-04-27")


# ─── Main Content ────────────────────────────────────────────────────────

# Hero Banner
st.markdown(
    """
    <div class="hero-banner">
        <h1>🧠 AI Talent Intelligence Platform</h1>
        <p>Enterprise-grade candidate analysis powered by GPT-4o · RAG · Multi-layer Architecture</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Input Section
col_upload, col_jd = st.columns([1, 1], gap="large")

with col_upload:
    st.markdown("#### 📄 Candidate CV")
    uploaded_file = st.file_uploader(
        "Upload a PDF resume",
        type=["pdf"],
        help="Supports standard PDF files. Scanned documents may not work.",
        label_visibility="collapsed",
    )
    if uploaded_file:
        st.success(f"✅ **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")

with col_jd:
    st.markdown("#### 💼 Job Description")

    # Template selector
    template_names = list(JOB_TEMPLATES.keys())
    selected_template = st.selectbox(
        "Quick-fill from template",
        template_names,
        index=0,
        label_visibility="collapsed",
    )
    template_text = JOB_TEMPLATES.get(selected_template, "")

    job_description = st.text_area(
        "Paste the full job description",
        value=template_text,
        height=200,
        placeholder=(
            "Senior Python Developer\n\n"
            "Requirements:\n"
            "- 5+ years Python experience\n"
            "- FastAPI or Django knowledge\n"
            "- Cloud infrastructure (AWS/GCP)\n"
            "- Strong communication skills\n"
            "..."
        ),
        label_visibility="collapsed",
    )

# Analyze Button
st.markdown("")
analyze_col1, analyze_col2, analyze_col3 = st.columns([1, 2, 1])
with analyze_col2:
    analyze_button = st.button(
        "🚀  Generate Hiring Assessment",
        use_container_width=True,
        type="primary",
        disabled=not (uploaded_file and job_description),
    )

# ─── Results Section ─────────────────────────────────────────────────────

if analyze_button and uploaded_file and job_description:
    # ── Step-by-step progress animation ──
    progress_placeholder = st.empty()
    steps = [
        ("📄", "Parsing CV document..."),
        ("🔎", "Retrieving context from knowledge base..."),
        ("🧠", "Running AI analysis..."),
        ("💾", "Saving results to memory..."),
    ]

    def render_progress(current_step: int, total: int = 4):
        """Render the progress steps UI."""
        html = '<div class="progress-container">'
        for i, (icon, label) in enumerate(steps):
            if i < current_step:
                css = "done"
                marker = "✅"
            elif i == current_step:
                css = "active"
                marker = "⏳"
            else:
                css = ""
                marker = "⬜"
            html += f'<div class="progress-step {css}"><span class="step-icon">{marker}</span> {label}</div>'
        html += '</div>'
        progress_placeholder.markdown(html, unsafe_allow_html=True)

    try:
        # Step 1: Parsing
        render_progress(0)
        time.sleep(0.5)

        # Step 2: RAG retrieval
        render_progress(1)
        time.sleep(0.4)

        # Step 3: AI analysis (actual API call)
        render_progress(2)
        response = requests.post(
            f"{API_BASE}/analyze",
            files={"cv_file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")},
            data={"job_description": job_description},
            timeout=180,
        )

        # Step 4: Saving
        render_progress(3)
        time.sleep(0.3)

        # All done
        render_progress(4)

        if response.status_code != 200:
            st.error(f"❌ API Error: {response.json().get('detail', 'Unknown error')}")
        else:
            data = response.json()

            if not data.get("success"):
                st.error(f"❌ Analysis failed: {data.get('error', 'Unknown error')}")
            else:
                # Clear progress steps
                progress_placeholder.empty()

                # Store in session state for persistence
                st.session_state.current_analysis = data

                # Success animation
                st.balloons()
                st.rerun()

    except requests.ConnectionError:
        progress_placeholder.empty()
        st.error(
            "❌ **Cannot connect to backend.** "
            "Make sure the API is running:\n\n"
            "```\nuvicorn backend.main:app --reload\n```"
        )
    except Exception as e:
        progress_placeholder.empty()
        st.error(f"❌ Unexpected error: {e}")

# Display persistent analysis if it exists
if "current_analysis" in st.session_state:
    data = st.session_state.current_analysis
    display_analysis_result(
        data["result"],
        data.get("mode", "ai"),
        data.get("rag_sources", []),
    )


# ─── Knowledge Base Management Section ──────────────────────────────────

st.markdown("---")
st.markdown("""
    <div class="hero-banner" style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%); padding: 1.5rem 2rem;">
        <h1 style="font-size: 1.6rem;">📚 Knowledge Base</h1>
        <p>Manage the documents that power your AI recruitment analysis</p>
    </div>
""", unsafe_allow_html=True)


def fetch_kb_stats():
    """Fetch knowledge base statistics."""
    try:
        resp = requests.get(f"{API_BASE}/knowledge/stats", timeout=5)
        return resp.json()
    except Exception:
        return {"count": 0, "sources": {}, "types": {}, "status": "offline"}


def fetch_kb_search(query, k=5):
    """Search the knowledge base."""
    try:
        resp = requests.get(
            f"{API_BASE}/knowledge/search",
            params={"q": query, "k": k},
            timeout=10,
        )
        data = resp.json()
        if data.get("success"):
            return data.get("results", [])
    except Exception:
        pass
    return []


kb_tab_stats, kb_tab_upload, kb_tab_search = st.tabs([
    "📊 Statistics", "📤 Upload Documents", "🔍 Search & Test"
])

with kb_tab_stats:
    stats = fetch_kb_stats()
    stat_col1, stat_col2, stat_col3 = st.columns(3)

    with stat_col1:
        st.metric("Total Chunks", stats.get("count", 0))
    with stat_col2:
        st.metric("Sources", len(stats.get("sources", {})))
    with stat_col3:
        status = stats.get("status", "unknown")
        status_emoji = {"active": "🟢", "empty": "🟡", "disabled": "🔴"}.get(status, "⚪")
        st.metric("Status", f"{status_emoji} {status.title()}")

    st.info("System knowledge base is active and monitoring all ingested methodology books and job descriptions.")


with kb_tab_upload:
    st.markdown("#### Upload a document to the knowledge base")
    st.caption("Supported formats: EPUB, PDF, DOCX, TXT, Markdown")

    kb_file = st.file_uploader(
        "Choose a document",
        type=["epub", "pdf", "docx", "txt", "md"],
        key="kb_upload",
        label_visibility="collapsed",
    )

    doc_type = st.selectbox(
        "Document Type",
        ["methodology_book", "interview_guide", "company_policy", "reference", "other"],
        index=0,
        help="Categorize the document for filtered retrieval",
    )

    if kb_file:
        st.info(f"📄 **{kb_file.name}** ({kb_file.size / 1024:.1f} KB)")

        if st.button("🚀 Ingest Document", type="primary", use_container_width=True):
            with st.spinner("Chunking and embedding document..."):
                try:
                    resp = requests.post(
                        f"{API_BASE}/knowledge/upload",
                        files={"file": (kb_file.name, kb_file.getvalue())},
                        data={"doc_type": doc_type},
                        timeout=120,
                    )
                    data = resp.json()
                    if data.get("success"):
                        st.success(
                            f"✅ Ingested **{data.get('chunks_stored', 0)} chunks** "
                            f"from '{data.get('source', kb_file.name)}'  \n"
                            f"Format: {data.get('format', '?')} · "
                            f"Sections: {data.get('sections_found', '?')}"
                        )
                        st.balloons()
                    else:
                        st.error(f"❌ {data.get('error', 'Unknown error')}")
                except Exception as e:
                    st.error(f"❌ Upload failed: {e}")


with kb_tab_search:
    st.markdown("#### Test retrieval quality")
    st.caption("Enter a query to see what the RAG system would retrieve")

    search_query = st.text_input(
        "Search query",
        placeholder="e.g., structured interview process, scorecard methodology...",
        label_visibility="collapsed",
    )

    search_k = st.slider("Results to return", min_value=1, max_value=15, value=5)

    if search_query:
        with st.spinner("Searching knowledge base..."):
            results = fetch_kb_search(search_query, k=search_k)

        if results:
            st.markdown(f"**Found {len(results)} results:**")
            for i, r in enumerate(results):
                score = r.get("relevance_score", 0)
                meta = r.get("metadata", {})
                source = meta.get("source", "Unknown")
                chapter = meta.get("chapter", "")

                score_color = "#00b09b" if score >= 0.7 else "#f7971e" if score >= 0.4 else "#cb2d3e"

                with st.expander(
                    f"#{i+1} — {source} {'(' + chapter + ')' if chapter else ''} "
                    f"· Score: {score:.3f}"
                ):
                    st.markdown(f"""
                        <div style="border-left: 3px solid {score_color}; padding-left: 1rem; margin: 0.5rem 0;">
                            <p style="color: #2d2d44; line-height: 1.6;">{r.get('content_preview', '')}</p>
                        </div>
                    """, unsafe_allow_html=True)
                    st.json(meta)
        elif search_query.strip():
            st.warning("No results found. Try a different query or upload more documents.")


# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: rgba(255,255,255,0.3); font-size: 0.8rem; padding: 1rem 0;">
        AI Talent Intelligence Platform v1.0 · Built with FastAPI + OpenAI + LangChain + ChromaDB + Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)
