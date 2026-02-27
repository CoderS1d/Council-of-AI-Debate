import streamlit as st
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from council.orchestrator import run_council
from council.llm import create_llm_client_from_env
from council.schema import Message
from feedback import store as feedback_store

# Load environment variables
load_dotenv()

st.set_page_config(
    page_title="Council of AI",
    page_icon="🧠",
    layout="wide"
)

# Modern CSS styling
MODERN_CSS = """
<style>
    /* Global container styling */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Header card */
    .header-card {
        background: linear-gradient(135deg, #1E1B4B 0%, #312E81 50%, #1E1B4B 100%);
        border: 1px solid rgba(124, 58, 237, 0.4);
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.4), 0 0 40px rgba(124, 58, 237, 0.2);
        text-align: center;
    }
    
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #A78BFA 0%, #7C3AED 50%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        color: #D1D5DB;
        font-size: 1rem;
        margin-bottom: 1rem;
    }
    
    /* Card containers */
    .card {
        background: linear-gradient(135deg, #111A2E 0%, #162032 100%);
        border: 1px solid rgba(124, 58, 237, 0.2);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3), 0 0 20px rgba(124, 58, 237, 0.1);
        transition: all 0.3s ease;
    }
    
    .card:hover {
        border-color: rgba(124, 58, 237, 0.4);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4), 0 0 30px rgba(124, 58, 237, 0.15);
        transform: translateY(-2px);
    }
    
    /* Pill tags */
    .pill {
        display: inline-block;
        background: linear-gradient(135deg, #7C3AED 0%, #5B21B6 100%);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 500;
        margin: 0.25rem;
        box-shadow: 0 2px 4px rgba(124, 58, 237, 0.3);
    }
    
    /* Chat bubbles for debate log */
    .chat-bubble {
        background: linear-gradient(135deg, #1a2234 0%, #243044 100%);
        border-left: 4px solid #10B981;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }
    
    .chat-meta {
        color: #10B981;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .chat-content {
        color: #E5E7EB;
        line-height: 1.6;
    }
    
    /* Judge final answer highlight */
    .judge-final {
        background: linear-gradient(135deg, #2D1B4E 0%, #3D2754 100%);
        border: 2px solid #7C3AED;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 8px 16px rgba(124, 58, 237, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.1);
    }
    
    /* Section headers */
    h3 {
        color: #A78BFA;
        font-weight: 600;
        margin-top: 1rem;
        margin-bottom: 0.75rem;
        border-bottom: 2px solid rgba(124, 58, 237, 0.3);
        padding-bottom: 0.5rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #7C3AED 0%, #6D28D9 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(124, 58, 237, 0.3);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%);
        box-shadow: 0 6px 12px rgba(124, 58, 237, 0.4);
        transform: translateY(-2px);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #162032 0%, #1E2840 100%);
        border: 1px solid rgba(124, 58, 237, 0.2);
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: rgba(124, 58, 237, 0.4);
        background: linear-gradient(135deg, #1E2840 0%, #243048 100%);
    }
    
    /* Input field styling */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: #162032;
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 8px;
        color: #E5E7EB;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #7C3AED;
        box-shadow: 0 0 0 2px rgba(124, 58, 237, 0.2);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #0B1220 0%, #111A2E 100%);
    }
    
    /* Info boxes */
    .stAlert {
        background: linear-gradient(135deg, #162032 0%, #1E2840 100%);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 8px;
    }
    
    /* Success message */
    .stSuccess {
        background: linear-gradient(135deg, #064E3B 0%, #065F46 100%);
        border-left: 4px solid #10B981;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #7C3AED !important;
    }
    
    /* Slider */
    .stSlider > div > div > div > div {
        background: #7C3AED;
    }
    
    /* Selectbox and other inputs */
    .stSelectbox > div > div > div {
        background: #162032;
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 8px;
    }
    
    /* Dividers */
    hr {
        border-color: rgba(124, 58, 237, 0.2);
        margin: 1rem 0;
    }
    
    /* Preference order caption */
    .caption {
        color: #A78BFA;
        font-style: italic;
        font-size: 0.9rem;
    }
    
    /* Placeholder text */
    .placeholder {
        color: #9CA3AF;
        font-style: italic;
        text-align: center;
        padding: 2rem;
    }
    
    /* Artifact container */
    .artifact-container {
        background: linear-gradient(135deg, #0F1419 0%, #1A1F2E 100%);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 8px;
        padding: 1.5rem;
        margin-top: 1rem;
        font-family: 'Courier New', monospace;
        color: #E5E7EB;
        line-height: 1.8;
        white-space: pre-wrap;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    /* Feedback card */
    .feedback-card {
        background: linear-gradient(135deg, #111A2E 0%, #162032 100%);
        border: 1px solid rgba(124, 58, 237, 0.3);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3), 0 0 20px rgba(124, 58, 237, 0.15);
    }
    
    /* Agent emojis in meta line */
    .agent-emoji {
        font-size: 1.1rem;
        margin-right: 0.3rem;
    }
</style>
"""

st.markdown(MODERN_CSS, unsafe_allow_html=True)

# Key helper function for namespaced unique keys
def k(name: str) -> str:
    """Generate namespaced key to prevent duplicates."""
    return f"council_{name}"

# Initialize feedback database
try:
    feedback_store.init_db()
except Exception as e:
    pass  # DB already initialized

# Initialize session state
if 'last_run' not in st.session_state:
    st.session_state['last_run'] = None
if 'feedback_ratings' not in st.session_state:
    st.session_state['feedback_ratings'] = {}
if 'artifact_text' not in st.session_state:
    st.session_state['artifact_text'] = None
if 'last_feedback_save' not in st.session_state:
    st.session_state['last_feedback_save'] = None


# Helper function for artifact generation
def generate_artifact(artifact_type: str, question: str, judge_answer: str, top_replies: list) -> str:
    """Generate an artifact using the LLM based on debate results."""
    
    # Build context from top agent replies
    top_context = ""
    if top_replies:
        top_context = "\n\nTop Agent Responses:\n"
        for i, reply in enumerate(top_replies[:2], 1):
            top_context += f"\n{i}. {reply.agent_name}:\n{reply.content}\n"
    
    # Create prompt based on artifact type
    if artifact_type == "Action Checklist":
        prompt = f"""Based on this debate about: "{question}"

Judge's Conclusion:
{judge_answer}
{top_context}

Create a practical action checklist with 5-7 specific, actionable items.
Format as:
[ ] Item 1
[ ] Item 2
etc.

Keep items concrete and implementable."""
    
    elif artifact_type == "Study Notes":
        prompt = f"""Based on this debate about: "{question}"

Judge's Conclusion:
{judge_answer}
{top_context}

Create concise study notes with:
• Key Concepts (3-5 bullet points)
• Important Takeaways (2-3 bullets)
• Things to Remember (2-3 bullets)

Format for easy reading and review."""
    
    elif artifact_type == "Tweet Summary":
        prompt = f"""Based on this debate about: "{question}"

Judge's Conclusion:
{judge_answer}
{top_context}

Write a compelling 1-2 tweet summary (max 280 chars) that captures the essence.
Make it engaging and shareable."""
    
    else:
        prompt = f"Summarize this debate:\n\nQuestion: {question}\n\nAnswer: {judge_answer}"
    
    # Use LLM to generate artifact
    try:
        client = create_llm_client_from_env()
        messages = [
            Message(role="system", content="You are a helpful assistant that creates concise, useful artifacts from debate content."),
            Message(role="user", content=prompt)
        ]
        
        result = client.chat([m.model_dump() for m in messages], temperature=0.5)
        return result.content
    
    except Exception as e:
        return f"Error generating artifact: {str(e)}"


# ============= SIDEBAR: ALL SETTINGS =============
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    
    # Provider selection
    sb_provider = st.selectbox(
        "Provider",
        ["ollama", "deepseek"],
        key=k("sb_provider"),
        help="Choose LLM provider"
    )
    
    # Model input with default based on provider
    default_model = os.getenv("DEFAULT_MODEL_OLLAMA", "llama3.1:8b") if sb_provider == "ollama" else os.getenv("DEFAULT_MODEL_DEEPSEEK", "deepseek-reasoner")
    sb_model = st.text_input(
        "Model",
        value=default_model,
        key=k("sb_model"),
        help="Model name to use"
    )
    
    # Temperature slider
    sb_temperature = st.slider(
        "Temperature",
        0.0, 1.2, 0.7, 0.1,
        key=k("sb_temperature"),
        help="Controls randomness (0=deterministic, 1.2=creative)"
    )
    
    # Debate rounds slider
    sb_rounds = st.slider(
        "Debate Rounds",
        1, 3, 2,
        key=k("sb_rounds"),
        help="Number of back-and-forth debate rounds"
    )
    
    # Personalization toggle
    model_exists = Path("models/ranker.joblib").exists()
    sb_personalization_label = "✨ Personalization" + (" (Active)" if model_exists else " (No Model)")
    sb_use_personalization = st.checkbox(
        sb_personalization_label,
        value=model_exists,
        key=k("sb_personalization"),
        disabled=not model_exists,
        help="Reorder responses by your predicted preferences"
    )
    
    st.markdown("---")
    
    # History section
    st.markdown("## 📜 History")
    
    try:
        recent_runs = feedback_store.list_recent_runs(limit=10)
        
        if recent_runs:
            for run_summary in recent_runs:
                run_id_short = run_summary['run_id'][:8]
                question_preview = run_summary['question'][:35] + "..." if len(run_summary['question']) > 35 else run_summary['question']
                
                if st.button(
                    f"🕐 {run_id_short}\n{question_preview}",
                    key=k(f"hist_{run_summary['run_id']}"),
                    use_container_width=True
                ):
                    # Load this run
                    loaded_run = feedback_store.load_run(run_summary['run_id'])
                    if loaded_run:
                        st.session_state['last_run'] = loaded_run
                        st.session_state['feedback_ratings'] = {}
                        st.rerun()
        else:
            st.info("No saved runs yet")
    
    except Exception as e:
        st.warning(f"Could not load history: {e}")
    
    st.markdown("---")
    st.caption("💡 Tip: Click a run to reload it")

# ============= HEADER CARD =============
st.markdown("""
<div class="header-card">
    <div class="header-title">🧠 Council of AI</div>
    <div class="header-subtitle">Multi-agent debate + judge synthesis • DeepSeek + Ollama • Learns your preferences</div>
    <div>
        <span class="pill">💬 Debate</span>
        <span class="pill">⭐ Feedback</span>
        <span class="pill">🎯 Training</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ============= MAIN TWO-COLUMN LAYOUT =============
col_left, col_right = st.columns([3, 2])

# ============= LEFT COLUMN =============
with col_left:
    # Ask the Council card
    st.markdown("### 📝 Ask the Council")
    
    question = st.text_area(
        "What question should the council debate?",
        placeholder="e.g., Should I learn Python or JavaScript first as a beginner?",
        height=100,
        key=k("main_question"),
        label_visibility="collapsed"
    )
    
    run_button = st.button("🚀 Run Council Debate", type="primary", use_container_width=True, key=k("main_run_btn"))
    
    if run_button and question:
        with st.spinner("🤖 Council debating..."):
            try:
                # Temporarily override env for this run
                os.environ["DEFAULT_PROVIDER"] = sb_provider
                if sb_provider == "ollama":
                    os.environ["DEFAULT_MODEL_OLLAMA"] = sb_model
                else:
                    os.environ["DEFAULT_MODEL_DEEPSEEK"] = sb_model
                
                # Run the debate
                result = run_council(
                    question=question,
                    provider_choice=sb_provider,
                    temperature=sb_temperature,
                    debate_rounds=sb_rounds,
                    use_personalization=sb_use_personalization
                )
                
                # Save to database
                feedback_store.save_run(result)
                
                # Store in session state
                st.session_state['last_run'] = result
                st.session_state['feedback_ratings'] = {}  # Reset ratings
                st.success("✅ Debate completed and saved!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Show results if available
    if st.session_state['last_run']:
        run = st.session_state['last_run']
        
        st.markdown("---")
        st.markdown("### 💭 Agent Responses")
        
        # Show predicted preference order if personalization was used
        if run.preference_order:
            st.caption(f"🎯 **Predicted preference order:** {' → '.join(run.preference_order)}")
            if run.personalization_note:
                st.caption(f"💡 {run.personalization_note}")
        
        # Agent responses in expanders
        for reply in run.agent_replies:
            with st.expander(f"**{reply.agent_name}**", expanded=False):
                st.write(reply.content)
        
        # Judge final answer (highlighted)
        if run.judge_final:
            st.markdown("---")
            st.markdown("### ⚖️ Judge's Final Answer")
            st.markdown(f"""
<div class="judge-final">
{run.judge_final}
</div>
""", unsafe_allow_html=True)
        
        # Artifact Generator Section
        if run.judge_final:
            st.markdown("---")
            st.markdown("### 🎨 Generate Artifact")
            
            art_col1, art_col2 = st.columns([3, 1])
            
            with art_col1:
                artifact_type = st.selectbox(
                    "Choose artifact type:",
                    ["Action Checklist", "Study Notes", "Tweet Summary"],
                    key=k("art_type"),
                    label_visibility="collapsed"
                )
            
            with art_col2:
                generate_btn = st.button(
                    "✨ Generate",
                    type="primary",
                    use_container_width=True,
                    key=k("art_btn")
                )
            
            if generate_btn:
                with st.spinner(f"Generating {artifact_type}..."):
                    artifact_text = generate_artifact(
                        artifact_type=artifact_type,
                        question=run.question,
                        judge_answer=run.judge_final,
                        top_replies=run.agent_replies
                    )
                    st.session_state['artifact_text'] = artifact_text
                    st.rerun()
            
            # Display artifact if generated
            if st.session_state['artifact_text']:
                st.markdown(f"**Generated {artifact_type}:**")
                st.markdown(f"""
<div class="artifact-container">
{st.session_state['artifact_text']}
</div>
""", unsafe_allow_html=True)
        
        # Feedback Section (under artifacts)
        st.markdown("---")
        st.markdown("### 📊 Save Feedback")
        
        # Feedback card container
        st.markdown('<div class="feedback-card">', unsafe_allow_html=True)
        
        # Agent ratings
        st.markdown("**Rate each agent's response (1-5):**")
        rating_cols = st.columns(len(run.agent_replies))
        for idx, reply in enumerate(run.agent_replies):
            with rating_cols[idx]:
                rating = st.slider(
                    reply.agent_name,
                    1, 5, 3,
                    key=k(f"fb_rating_{reply.agent_name}")
                )
                st.session_state['feedback_ratings'][reply.agent_name] = rating
        
        st.markdown("")
        
        # Best response selection
        fb_col1, fb_col2 = st.columns([2, 1])
        
        with fb_col1:
            st.markdown("**Overall best response:**")
            agent_names = ["Analyst", "Skeptic", "Coach", "Empath", "Judge"]
            best_response = st.radio(
                "Select best:",
                agent_names,
                key=k("fb_best_choice"),
                horizontal=True,
                label_visibility="collapsed"
            )
        
        with fb_col2:
            save_feedback_btn = st.button(
                "💾 Save Feedback",
                type="primary",
                use_container_width=True,
                key=k("fb_save_btn")
            )
        
        # Save feedback logic
        if save_feedback_btn:
            try:
                from datetime import datetime
                
                feedback_store.save_feedback(
                    run_id=run.run_id,
                    ratings_dict=st.session_state['feedback_ratings'],
                    best_choice=best_response
                )
                
                # Store timestamp
                st.session_state['last_feedback_save'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Show toast notification
                st.toast("✅ Feedback saved successfully!", icon="✅")
                st.success(f"Saved at {st.session_state['last_feedback_save']} | Best: {best_response}")
            
            except Exception as e:
                st.error(f"❌ Error saving feedback: {e}")
        
        # Show last saved timestamp if available
        if st.session_state['last_feedback_save']:
            st.caption(f"💾 Last saved: {st.session_state['last_feedback_save']}")
        
        st.markdown('</div>', unsafe_allow_html=True)

# ============= RIGHT COLUMN =============
with col_right:
    st.markdown("### 💬 Debate Log")
    
    if st.session_state['last_run']:
        run = st.session_state['last_run']
        
        # Agent emoji mapping
        agent_emojis = {
            "Analyst": "🧠",
            "Skeptic": "🪓",
            "Coach": "🧭",
            "Empath": "💛",
            "Judge": "⚖️"
        }
        
        # Filter dropdown
        filter_options = ["All", "Analyst only", "Skeptic only", "Coach only", "Empath only"]
        selected_filter = st.selectbox(
            "Filter by agent:",
            filter_options,
            key=k("log_debate_filter"),
            label_visibility="collapsed"
        )
        
        if run.debate_log:
            # Apply filter
            filtered_turns = run.debate_log
            if selected_filter != "All":
                filter_agent = selected_filter.replace(" only", "")
                filtered_turns = [turn for turn in run.debate_log if turn.speaker == filter_agent]
            
            if filtered_turns:
                for turn in filtered_turns:
                    targets_str = f" → {', '.join(turn.targets)}" if turn.targets else ""
                    agent_emoji = agent_emojis.get(turn.speaker, "💬")
                    
                    st.markdown(f"""
<div class="chat-bubble">
    <div class="chat-meta"><span class="agent-emoji">{agent_emoji}</span>[Turn {turn.turn_index}] {turn.speaker}{targets_str}</div>
    <div class="chat-content">{turn.content}</div>
</div>
""", unsafe_allow_html=True)
            else:
                st.info(f"No turns from {filter_agent}")
        else:
            st.info("No debate turns recorded for this run")
    else:
        st.markdown('<div class="placeholder">👈 Run a debate to see the conversation log here</div>', unsafe_allow_html=True)
