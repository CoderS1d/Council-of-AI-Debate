import streamlit as st
import json
import os
from dotenv import load_dotenv
from council.orchestrator import run_council
from council.llm import create_llm_client_from_env
from council.schema import Message
from feedback import store as feedback_store

# Load environment variables
load_dotenv()

st.set_page_config(
    page_title="Council of AI",
    page_icon="�",
    layout="wide"
)

# Modern CSS styling
MODERN_CSS = """
<style>
    /* Global container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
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
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        margin: 0.25rem;
        box-shadow: 0 2px 4px rgba(124, 58, 237, 0.3);
    }
    
    /* Chat bubbles for debate log */
    .chat-bubble {
        background: linear-gradient(135deg, #1a2234 0%, #243044 100%);
        border-left: 4px solid #7C3AED;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }
    
    .chat-bubble.agent {
        border-left-color: #10B981;
    }
    
    .chat-bubble.judge {
        border-left-color: #F59E0B;
        background: linear-gradient(135deg, #2D1810 0%, #3D2414 100%);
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
    
    /* Title styling */
    h1 {
        background: linear-gradient(135deg, #7C3AED 0%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        margin-bottom: 1rem;
    }
    
    /* Section headers */
    h3 {
        color: #A78BFA;
        font-weight: 600;
        margin-top: 1.5rem;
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
        margin: 1.5rem 0;
    }
    
    /* Agent name badges */
    .agent-badge {
        display: inline-block;
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        color: white;
        padding: 0.35rem 0.85rem;
        border-radius: 6px;
        font-size: 0.9rem;
        font-weight: 600;
        margin-right: 0.5rem;
        box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
    }
    
    /* Preference order styling */
    .caption {
        color: #A78BFA;
        font-style: italic;
    }
</style>
"""

st.markdown(MODERN_CSS, unsafe_allow_html=True)

# Initialize session state
if 'last_run' not in st.session_state:
    st.session_state['last_run'] = None
if 'artifact_text' not in st.session_state:
    st.session_state['artifact_text'] = None
if 'feedback_ratings' not in st.session_state:
    st.session_state['feedback_ratings'] = {}
if 'loaded_from_history' not in st.session_state:
    st.session_state['loaded_from_history'] = False

# ============= SIDEBAR: HISTORY =============
with st.sidebar:
    st.markdown("## 📜 History")
    
    try:
        recent_runs = feedback_store.list_recent_runs(limit=10)
        
        if recent_runs:
            for run_summary in recent_runs:
                run_id_short = run_summary['run_id'][:8]
                question_preview = run_summary['question'][:40] + "..." if len(run_summary['question']) > 40 else run_summary['question']
                
                if st.button(
                    f"🕐 {run_id_short}\n{question_preview}",
                    key=f"hist_{run_summary['run_id']}",
                    use_container_width=True
                ):
                    # Load this run
                    loaded_run = feedback_store.load_run(run_summary['run_id'])
                    if loaded_run:
                        st.session_state['last_run'] = loaded_run
                        st.session_state['artifact_text'] = None
                        st.session_state['feedback_ratings'] = {}
                        st.session_state['loaded_from_history'] = True
                        st.rerun()
        else:
            st.info("No saved runs yet")
    
    except Exception as e:
        st.warning(f"Could not load history: {e}")
    
    st.markdown("---")
    st.markdown("💡 **Tip:** Click a run to reload it")

# Title
st.title("🤖 Council of AI")

# Show loaded indicator if from history
if st.session_state.get('loaded_from_history', False):
    st.success("✅ Loaded from history")
    st.session_state['loaded_from_history'] = False

# Controls row
st.markdown("### ⚙️ Controls")
ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4, ctrl_col5 = st.columns([2, 3, 2, 2, 2])

with ctrl_col1:
    provider = st.selectbox("Provider", ["ollama", "deepseek"], key="provider")

with ctrl_col2:
    # Default model based on provider
    default_model = os.getenv("DEFAULT_MODEL_OLLAMA", "llama3.1:8b") if provider == "ollama" else os.getenv("DEFAULT_MODEL_DEEPSEEK", "deepseek-reasoner")
    model = st.text_input("Model", value=default_model, key="model")

with ctrl_col3:
    temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1, key="temp")

with ctrl_col4:
    debate_rounds = st.slider("Debate Rounds", 1, 3, 2, key="rounds")

with ctrl_col5:
    from pathlib import Path
    model_exists = Path("models/ranker.joblib").exists()
    personalization_label = "Personalization" + (" ✓" if model_exists else " (no model)")
    use_personalization = st.checkbox(personalization_label, value=model_exists, key="personalization", 
                                      disabled=not model_exists,
                                      help="Reorder responses by your predicted preferences (requires trained model)")

st.markdown("---")

# Main two-column layout
col_left, col_right = st.columns([1, 1])

# ============= LEFT COLUMN =============
with col_left:
    st.markdown("### 📝 Your Question")
    
    question = st.text_area(
        "Ask a question for the council to debate:",
        placeholder="e.g., Should I learn Python or JavaScript first?",
        height=120,
        key="question_input"
    )
    
    run_button = st.button("🚀 Run Council Debate", type="primary", use_container_width=True)
    
    if run_button and question:
        with st.spinner("🤖 Council debating..."):
            try:
                # Temporarily override env for this run
                os.environ["DEFAULT_PROVIDER"] = provider
                if provider == "ollama":
                    os.environ["DEFAULT_MODEL_OLLAMA"] = model
                else:
                    os.environ["DEFAULT_MODEL_DEEPSEEK"] = model
                
                # Run the debate
                result = run_council(
                    question=question,
                    provider_choice=provider,
                    temperature=temperature,
                    debate_rounds=debate_rounds,
                    use_personalization=use_personalization
                )
                
                # Save to database
                feedback_store.save_run(result)
                
                # Store in session state
                st.session_state['last_run'] = result
                st.session_state['artifact_text'] = None  # Reset artifact
                st.session_state['feedback_ratings'] = {}  # Reset ratings
                st.success("✅ Debate completed and saved!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Show results if available
    if st.session_state['last_run']:
        run = st.session_state['last_run']
        
        st.markdown("---")
        st.markdown("### 💭 Agent Initial Responses")
        Show predicted preference order if personalization was used
        if run.preference_order:
            st.caption(f"🎯 **Predicted preference order:** {' → '.join(run.preference_order)}")
            if run.personalization_note:
                st.caption(f"💡 {run.personalization_note}")
        
        # 
        # Agent responses in expanders
        for reply in run.agent_replies:
            with st.expander(f"**{reply.agent_name}**", expanded=False):
                st.write(reply.content)
        
        # Judge final answer (highlighted)
        if run.judge_final:
            st.markdown("---")
            st.markdown("### ⚖️ Judge's Final Answer")
            st.info(run.judge_final)
        
        # Artifact generation section
        st.markdown("---")
        st.markdown("### 🎨 Generate Artifact")
        
        artifact_col1, artifact_col2 = st.columns([3, 1])
        
        with artifact_col1:
            artifact_type = st.selectbox(
                "Choose artifact type:",
                ["Action Checklist", "Study Notes", "Tweet Summary"],
                key="artifact_type"
            )
        
        with artifact_col2:
            generate_artifact_btn = st.button("Generate", key="gen_artifact")
        
        if generate_artifact_btn:
            with st.spinner(f"Generating {artifact_type}..."):
                try:
                    artifact_prompt = _create_artifact_prompt(artifact_type, run.question, run.judge_final)
                    
                    # Use LLM to generate artifact
                    client = create_llm_client_from_env()
                    messages = [
                        Message(role="system", content="You are a helpful assistant that creates concise, useful artifacts."),
                        Message(role="user", content=artifact_prompt)
                    ]
                    
                    result = client.chat([m.model_dump() for m in messages], temperature=0.5)
                    st.session_state['artifact_text'] = result.content
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error generating artifact: {e}")
        
        # Display artifact if generated
        if st.session_state['artifact_text']:
            st.markdown(f"**Generated {st.session_state.get('artifact_type', 'Artifact')}:**")
            st.code(st.session_state['artifact_text'], language=None)

# ============= RIGHT COLUMN =============
with col_right:
    st.markdown("### 💬 Debate Log")
    
    if st.session_state['last_run']:
        run = st.session_state['last_run']
        
        if run.debate_log:
            for turn in run.debate_log:
                targets_str = " → " + ", ".join(turn.targets) if turn.targets else ""
                st.markdown(f"**[Turn {turn.turn_index}] {turn.speaker}{targets_str}**")
                st.write(turn.content)
                st.divider()
        else:
            st.info("No debate turns recorded")
    else:
        st.info("👈 Run a debate to see the conversation log here")

# ============= FEEDBACK SECTION (FULL WIDTH) =============
if st.session_state['last_run']:
    st.markdown("---")
    st.markdown("## 📊 Save Feedback")
    
    run = st.session_state['last_run']
    
    feedback_col1, feedback_col2 = st.columns([2, 1])
    
    with feedback_col1:
        st.markdown("**Rate each agent's response (1-5):**")
        
        rating_cols = st.columns(len(run.agent_replies))
        for idx, reply in enumerate(run.agent_replies):
            with rating_cols[idx]:
                rating = st.slider(
                    reply.agent_name,
                    1, 5, 3,
                    key=f"rating_{reply.agent_name}"
                )
                st.session_state['feedback_ratings'][reply.agent_name] = rating
    
    with feedback_col2:
        st.markdown("**Overall best response:**")
        
        options = [r.agent_name for r in run.agent_replies] + ["Judge"]
        best_response = st.radio(
            "Select best:",
            options,
            key="best_response"
        )
    
    # Save feedback button
    save_feedback_btn = st.button("💾 Save Feedback", type="secondary", use_container_width=True)
    
    if save_feedback_btn:
        try:
            # Save feedback to database
            feedback_store.save_feedback(
                run_id=run.run_id,
                ratings_dict=st.session_state['feedback_ratings'],
                best_choice=best_response
            )
            
            st.success(f"✅ Feedback saved! Best: {best_response}, Ratings: {st.session_state['feedback_ratings']}")
        
        except Exception as e:
            st.error(f"❌ Error saving feedback: {e}")


# Helper function for artifact generation
def _create_artifact_prompt(artifact_type: str, question: str, judge_answer: str) -> str:
    """Create a prompt for generating different artifact types"""
    
    if artifact_type == "Action Checklist":
        return f"""Based on this question and answer, create a concise action checklist.

Question: {question}

Answer: {judge_answer}

Create a numbered checklist of 5-7 specific, actionable items. Format as:
[ ] Item 1
[ ] Item 2
etc.

Keep it practical and implementable."""
    
    elif artifact_type == "Study Notes":
        return f"""Based on this question and answer, create study notes.

Question: {question}

Answer: {judge_answer}

Create concise study notes with:
- Key concepts (bullet points)
- Important takeaways
- Things to remember

Format for easy reading and review."""
    
    elif artifact_type == "Tweet Summary":
        return f"""Based on this question and answer, create a tweet-length summary.

Question: {question}

Answer: {judge_answer}

Write a compelling 1-2 tweet summary (280 chars max) that captures the essence.
Make it engaging and shareable."""
    
    return f"Summarize this in a useful format:\n\nQuestion: {question}\n\nAnswer: {judge_answer}"
