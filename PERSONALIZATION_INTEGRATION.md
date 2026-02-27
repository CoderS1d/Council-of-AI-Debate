# Personalization Integration - Summary

## Overview
Integrated the trained response quality ranker into the council debate workflow with a personalization toggle in the UI.

## Changes Made

### 1. **app/council/schema.py**
Added two new fields to `CouncilRun`:
```python
preference_order: Optional[List[str]] = None  # Predicted preference order of agent names
personalization_note: Optional[str] = None    # Note to judge about user preferences
```

### 2. **app/council/orchestrator.py**
Enhanced `run_council()` function:
- Added `use_personalization: bool = False` parameter
- After Phase A (initial agent responses), if personalization is enabled:
  - Loads trained model from `models/ranker.joblib`
  - Scores each agent's response using `ranker.predict(question, response)`
  - Reorders `agent_replies` by predicted quality score (descending)
  - Stores predicted order in `run.preference_order`
  - Generates personalization note for the judge based on top-scoring agent style
  - Passes personalization note to judge context in Phase C

Updated `_build_judge_context()`:
- Added `personalization_note` parameter
- Includes note in judge's context if provided

### 3. **app/ui.py**
Added personalization controls and display:
- **Controls Row**: Added 5th column with personalization checkbox
  - Shows "✓" if model exists at `models/ranker.joblib`
  - Disabled if no model found
  - Tooltip explains feature
- **Results Display**: 
  - Shows predicted preference order above agent expanders
  - Displays personalization note if available
- **Council Run**: Passes `use_personalization` to `run_council()`

## How It Works

### Training Phase (prerequisite)
```bash
cd council-of-ai
python -m app.training.train_ranker
```
This generates `models/ranker.joblib` from feedback data.

### Personalization Phase

1. **User enables toggle**: Checkbox appears in controls (only if model exists)

2. **Council debate runs**:
   - Agents generate initial responses (Phase A)
   - **Ranker scores each response** based on question + response embeddings
   - Responses reordered by predicted quality (best first)
   - Judge receives personalization note like:
     > "Based on past feedback, user tends to prefer analytical and data-driven responses. The Analyst's perspective may resonate most with them."

3. **User sees results**:
   - Predicted order shown: `Analyst → Coach → Empath → Skeptic`
   - Agent expanders display in personalized order
   - Judge's synthesis considers user preferences

## Personalization Logic

The system infers user preference style from the top-scoring agent:
- **Analyst** → analytical and data-driven
- **Coach** → practical and actionable
- **Empath** → empathetic and human-centered
- **Skeptic** → critical and questioning
- **High score (≥4.0)** → highly detailed and thorough
- **Default** → balanced and comprehensive

## Testing Instructions

### Step 1: Generate Training Data
```bash
# Run 3-5 debates and provide feedback ratings
streamlit run app/ui.py
```
- Ask different questions
- Rate each agent's response (1-5 scale)
- Select best response

### Step 2: Train Model
```bash
python -m app.training.train_ranker
```
Expected output:
```
Training Response Quality Ranker
===========================================
Loading dataset from: data/feedback_responses.csv
Found X responses with ratings
Training model...
Train R²:     0.XXXX
Test MAE:     0.XXXX
✅ Model saved to: models/ranker.joblib
```

### Step 3: Enable Personalization
```bash
streamlit run app/ui.py
```
- Check the **"Personalization ✓"** checkbox (now enabled)
- Ask the same question you asked before
- Observe:
  - Different ordering of agent responses
  - Predicted preference order displayed
  - Personalization note shown

### Step 4: Verify Ordering Changed
Compare two runs of the same question:
- **Without personalization**: Default order (Analyst, Skeptic, Coach, Empath)
- **With personalization**: Custom order based on your past ratings

## File Locations
- **Model**: `models/ranker.joblib`
- **Training data**: `data/feedback_responses.csv` (auto-generated)
- **Database**: `data/council.db` (stores runs and feedback)

## Technical Details

### Model Loading
```python
from training.train_ranker import ResponseRanker
ranker = ResponseRanker.load("models/ranker.joblib")
score = ranker.predict(question, response_text)  # Returns 1.0-5.0
```

### Scoring Process
1. Concatenates question + response: `"Question: X\n\nResponse: Y"`
2. Generates sentence embedding (384-dim vector)
3. Predicts quality rating using trained Ridge regression
4. Clips to valid range [1.0, 5.0]

### Reordering
```python
scored_replies = [(reply, score) for reply, score in ...]
scored_replies.sort(key=lambda x: x[1], reverse=True)  # Descending
run.agent_replies = [reply for reply, score in scored_replies]
run.preference_order = [reply.agent_name for reply in run.agent_replies]
```

## Benefits

1. **User-specific**: Learns from individual feedback patterns
2. **Non-invasive**: Optional feature (disabled by default)
3. **Transparent**: Shows predicted order and reasoning
4. **Adaptive**: Improves with more feedback
5. **Judge-aware**: Judge receives context about user preferences

## Future Enhancements
- Train per-user models (multi-user support)
- Confidence scores for predictions
- Preference explanation ("You prefer X because...")
- Active learning (prompt for feedback on uncertain predictions)
