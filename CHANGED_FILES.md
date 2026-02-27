# Changed Files Summary

## Files Modified

### 1. app/council/schema.py
**What changed**: Added preference tracking fields to CouncilRun

```python
class CouncilRun(BaseModel):
    """Complete record of a council debate run"""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    provider: str
    model_map: Dict[str, str]
    agent_replies: List[AgentReply] = Field(default_factory=list)
    debate_log: List[DebateTurn] = Field(default_factory=list)
    judge_final: Optional[str] = None
    preference_order: Optional[List[str]] = None  # NEW: Predicted order
    personalization_note: Optional[str] = None    # NEW: User preference note
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
```

---

### 2. app/council/orchestrator.py
**What changed**: Integrated ranker to score and reorder responses

#### Added imports:
```python
from pathlib import Path  # NEW
```

#### Updated function signature:
```python
def run_council(
    question: str,
    provider_choice: str = "ollama",
    model_choice_map: Optional[Dict[str, str]] = None,
    temperature: float = 0.7,
    debate_rounds: int = 2,
    use_personalization: bool = False  # NEW parameter
) -> CouncilRun:
```

#### Added after Phase A (line ~75):
```python
    # Personalization: Reorder replies by predicted preference
    if use_personalization:
        model_path = Path("models/ranker.joblib")
        if model_path.exists():
            print(f"\n🎯 Personalization: Loading trained model...")
            try:
                from training.train_ranker import ResponseRanker
                ranker = ResponseRanker.load(str(model_path))
                
                # Score each reply
                scored_replies = []
                for reply in run.agent_replies:
                    score = ranker.predict(question, reply.content)
                    scored_replies.append((reply, score))
                    print(f"  {reply.agent_name}: {score:.2f}")
                
                # Sort by score (descending)
                scored_replies.sort(key=lambda x: x[1], reverse=True)
                
                # Reorder replies
                run.agent_replies = [reply for reply, score in scored_replies]
                run.preference_order = [reply.agent_name for reply in run.agent_replies]
                
                # Generate personalization note for judge
                top_agent = run.agent_replies[0].agent_name
                avg_top_score = scored_replies[0][1]
                
                if avg_top_score >= 4.0:
                    preference_style = "highly detailed and thorough"
                elif top_agent == "Analyst":
                    preference_style = "analytical and data-driven"
                elif top_agent == "Coach":
                    preference_style = "practical and actionable"
                elif top_agent == "Empath":
                    preference_style = "empathetic and human-centered"
                elif top_agent == "Skeptic":
                    preference_style = "critical and questioning"
                else:
                    preference_style = "balanced and comprehensive"
                
                run.personalization_note = (
                    f"Note: Based on past feedback, user tends to prefer {preference_style} responses. "
                    f"The {top_agent}'s perspective may resonate most with them."
                )
                
                print(f"  ✓ Reordered by preference: {' > '.join(run.preference_order)}")
                print(f"  ✓ Style preference: {preference_style}")
                
            except Exception as e:
                print(f"  ✗ Personalization failed: {e}")
        else:
            print(f"\n⚠️  Personalization requested but no model found at {model_path}")
```

#### Updated judge context function signature:
```python
def _build_judge_context(
    question: str,
    agent_replies: List[AgentReply],
    debate_log: List[DebateTurn],
    personalization_note: Optional[str] = None  # NEW parameter
) -> str:
    """Build context for the judge's final decision"""
    context = f"QUESTION: {question}\n\n"
    
    if personalization_note:  # NEW: Include personalization
        context += f"PERSONALIZATION: {personalization_note}\n\n"
    
    context += "INITIAL ANSWERS:\n"
    # ... rest of function
```

#### Updated judge context call:
```python
    judge_context = _build_judge_context(
        question, 
        run.agent_replies, 
        run.debate_log,
        run.personalization_note  # NEW parameter
    )
```

---

### 3. app/ui.py
**What changed**: Added personalization checkbox and preference display

#### Controls section (line ~71):
```python
# Controls row
st.markdown("### ⚙️ Controls")
ctrl_col1, ctrl_col2, ctrl_col3, ctrl_col4, ctrl_col5 = st.columns([2, 3, 2, 2, 2])  # NEW: 5 columns

# ... existing controls ...

with ctrl_col5:  # NEW: Personalization toggle
    from pathlib import Path
    model_exists = Path("models/ranker.joblib").exists()
    personalization_label = "Personalization" + (" ✓" if model_exists else " (no model)")
    use_personalization = st.checkbox(
        personalization_label, 
        value=model_exists, 
        key="personalization", 
        disabled=not model_exists,
        help="Reorder responses by your predicted preferences (requires trained model)"
    )
```

#### Updated run_council call (line ~120):
```python
                result = run_council(
                    question=question,
                    provider_choice=provider,
                    temperature=temperature,
                    debate_rounds=debate_rounds,
                    use_personalization=use_personalization  # NEW parameter
                )
```

#### Results display (line ~145):
```python
        st.markdown("---")
        st.markdown("### 💭 Agent Initial Responses")
        
        # NEW: Show predicted preference order
        if run.preference_order:
            st.caption(f"🎯 **Predicted preference order:** {' → '.join(run.preference_order)}")
            if run.personalization_note:
                st.caption(f"💡 {run.personalization_note}")
        
        # Agent responses in expanders
        for reply in run.agent_replies:
            with st.expander(f"**{reply.agent_name}**", expanded=False):
                st.write(reply.content)
```

---

## New File Created

### PERSONALIZATION_INTEGRATION.md
Comprehensive documentation of the personalization feature including:
- Architecture overview
- How it works (training → scoring → reordering)
- Testing instructions
- Technical details
- Benefits and future enhancements

---

## Testing Checklist

- [ ] Run UI without model → checkbox disabled
- [ ] Add feedback to 3+ debates
- [ ] Train model → `python -m app.training.train_ranker`
- [ ] Verify `models/ranker.joblib` created
- [ ] Run UI with model → checkbox enabled
- [ ] Enable personalization toggle
- [ ] Run same question → observe different ordering
- [ ] Verify predicted order displayed
- [ ] Verify personalization note shown
- [ ] Check that judge synthesis considers preferences
