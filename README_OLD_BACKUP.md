<div align="center">

# 🧠 Council of AI

### *Where AI Agents Debate, You Decide*

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A sophisticated multi-agent AI debate system that leverages diverse perspectives to produce nuanced, well-reasoned answers. Watch specialized AI agents challenge each other, then choose your preferred response style through machine learning personalization.

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Training](#-training-from-feedback) • [Architecture](#-architecture) • [Roadmap](#-roadmap)

</div>

---

## Features

### 🤖 Multi-Agent Debate System
- **4 Specialized Agents**: Analyst (data-driven), Skeptic (critical), Coach (practical), Empath (human-centered)
- **Structured Debate Flow**: Initial responses → Multi-round debate → Judge synthesis
- **Dynamic Targeting**: Agents can address specific other agents during debate rounds

### ⚖️ Judge Synthesis
- Impartial judge agent evaluates all perspectives
- Synthesizes a balanced final answer with citations
- Considers strengths and weaknesses of each viewpoint

### 🔌 Dual LLM Support
- **DeepSeek**: Cloud-based reasoning models with extended chain-of-thought
- **Ollama**: Privacy-first local LLM execution (llama3.1, mistral, phi3, etc.)
- Easy provider switching via environment variables

### � Interactive UI
- Clean Streamlit interface with two-column layout
- Real-time debate log visualization with speaker targeting
- Artifact generation (action checklists, study notes, tweet summaries)
- History sidebar for browsing past debates

### 📊 Feedback & Learning
- Rate agent responses (1-5 stars) and select best answer
- SQLite storage for all debates and feedback
- Export datasets for training custom ranking models
- **Personalization**: Trained models reorder responses by predicted preference

### 🎯 Personalized Rankings
- Train models on your feedback patterns
- Automatic response reordering based on predicted quality
- Judge receives context about user style preferences
- Toggle personalization on/off in UI

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Streamlit UI (app/ui.py)                  │
│  ┌──────────────┐  ┌────────────────┐  ┌────────────────────┐  │
│  │   Controls   │  │ Agent Replies  │  │   Debate Log       │  │
│  │ & Question   │  │ (Ranked/Plain) │  │  (Real-time)       │  │
│  └──────┬───────┘  └────────┬───────┘  └─────────┬──────────┘  │
└─────────┼──────────────────┼────────────────────┼──────────────┘
          │                   │                     │
          ▼                   ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              Council Orchestrator (app/council/)                 │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Phase A: Initial Responses (4 agents in parallel)         │ │
│  │     → Optional: Ranker scores & reorders by preference     │ │
│  └──────────────────────┬─────────────────────────────────────┘ │
│  ┌──────────────────────▼─────────────────────────────────────┐ │
│  │  Phase B: Debate Rounds (agents challenge each other)      │ │
│  └──────────────────────┬─────────────────────────────────────┘ │
│  ┌──────────────────────▼─────────────────────────────────────┐ │
│  │  Phase C: Judge Synthesis (balanced final answer)          │ │
│  │     → Includes personalization note if model active        │ │
│  └──────────────────────┬─────────────────────────────────────┘ │
└─────────────────────────┼───────────────────────────────────────┘
                          │
          ┌───────────────┴───────────────────┐
          ▼                                   ▼
┌──────────────────────┐          ┌──────────────────────┐
│  LLM Client          │          │  Feedback Store      │
│  (app/council/llm/)  │          │  (app/feedback/)     │
│  ┌────────────────┐  │          │  ┌────────────────┐  │
│  │   DeepSeek     │  │          │  │  SQLite DB     │  │
│  │   +  Ollama    │  │          │  │  - runs table  │  │
│  └────────────────┘  │          │  │  - feedback    │  │
└──────────────────────┘          │  └────────────────┘  │
                                  └──────────────────────┘
                                            │
                    ┌───────────────────────┴───────────────────┐
                    ▼                                           ▼
          ┌──────────────────────┐                  ┌──────────────────────┐
          │  Dataset Generator   │                  │   Response Ranker    │
          │  (feedback/dataset)  │                  │  (training/ranker)   │
          │  - Export CSV        │                  │  - Sentence Encoder  │
          │  - Pairwise prefs    │                  │  - Ridge Regression  │
          └──────────────────────┘                  │  - Quality Predictor │
                                                     └──────────────────────┘
```

## Setup

### Prerequisites
- Python 3.9 or higher
- One of: DeepSeek API key OR Ollama installed locally

### 1. Create Virtual Environment

```bash
make venv
```

Or manually:
```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
make install
```

Or manually:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy `.env.example` to `.env` and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env` to set your API keys and preferences.

## 🔒 Security Best Practices

### Never Commit Secrets
- ✅ `.env` is in `.gitignore` - keep it that way
- ❌ Never commit API keys, even in example files
- ⚠️ Be careful with screenshots showing `.env` contents

### Rotate Keys Regularly
- **DeepSeek API keys**: Rotate every 90 days or after any potential exposure
- Use separate keys for dev/prod environments
- Revoke unused keys immediately at [platform.deepseek.com](https://platform.deepseek.com)

### Local Development
- Prefer Ollama for local testing to avoid API costs and key exposure
- Use DeepSeek only when you need cloud reasoning capabilities
- Never share your `.env` file with others

### Production Deployment
- Use environment variables or secret management services (AWS Secrets Manager, HashiCorp Vault)
- Never hardcode credentials in application code
- Implement API key rotation without downtime
- Monitor usage for anomalies

## Usage

### Run the Application

```bash
make run
```

Or manually:
```bash
streamlit run app/ui.py
```

The UI will open in your browser at `http://localhost:8501`

### Run Demo Without API Keys

Want to try the UI without setting up LLM providers? Use the demo seed script:

```bash
python app/demo_seed.py
streamlit run app/ui.py
```

This inserts 3 realistic debate runs with feedback. Check the history sidebar!

### Run Tests

```bash
make test
```

Or manually:
```bash
pytest tests/ -v
```

For quick test run without output:
```bash
pytest -q
```

## LLM Providers

The Council of AI supports two LLM providers that can be configured via environment variables.

### Provider A: DeepSeek (Cloud)

DeepSeek provides powerful reasoning models via an OpenAI-compatible REST API.

**Setup:**

1. **Get API Key**: Sign up at [https://platform.deepseek.com](https://platform.deepseek.com) and generate an API key

2. **Configure `.env`**:
   ```bash
   DEFAULT_PROVIDER=deepseek
   DEEPSEEK_API_KEY=your_api_key_here
   DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
   DEFAULT_MODEL_DEEPSEEK=deepseek-reasoner
   ```

3. **Test Connection**:
   ```bash
   python -m app.council.llm
   ```

**Available Models:**
- `deepseek-chat` - Fast general-purpose model
- `deepseek-reasoner` - Advanced reasoning with chain-of-thought

**API Details:**
- Endpoint: `POST {base_url}/chat/completions`
- Authentication: Bearer token in `Authorization` header
- Format: OpenAI-compatible chat completions
- Special feature: `reasoning_content` field for reasoner model

### Provider B: Ollama (Local)

Ollama runs LLMs locally on your machine, providing complete privacy and no API costs.

**Setup:**

1. **Install Ollama**:
   - **Windows/Mac/Linux**: Download from [https://ollama.ai](https://ollama.ai)
   - Or use package managers:
     ```bash
     # macOS
     brew install ollama
     
     # Linux
     curl -fsSL https://ollama.ai/install.sh | sh
     ```

2. **Start Ollama Service**:
   ```bash
   # The installer usually starts it automatically
   # If not, run:
   ollama serve
   ```

3. **Pull a Model**:
   ```bash
   # Recommended: Llama 3.1 8B (requires ~5GB RAM)
   ollama pull llama3.1:8b
   
   # Other options:
   ollama pull llama3.1:70b    # Larger, more capable (requires ~40GB RAM)
   ollama pull mistral          # Alternative model
   ollama pull phi3            # Smaller, faster (requires ~2GB RAM)
   ```

4. **Configure `.env`**:
   ```bash
   DEFAULT_PROVIDER=ollama
   OLLAMA_BASE_URL=http://localhost:11434
   DEFAULT_MODEL_OLLAMA=llama3.1:8b
   ```

5. **Test Connection**:
   ```bash
   python -m app.council.llm
   ```

**API Details:**
- Endpoint: `POST {base_url}/api/chat`
- No authentication required (local only)
- Format: Ollama's native chat API
- Supports various open-source models

### Switching Providers

Simply change the `DEFAULT_PROVIDER` in your `.env` file:

```bash
# Use DeepSeek
DEFAULT_PROVIDER=deepseek

# Use Ollama
DEFAULT_PROVIDER=ollama
```

Then restart the Streamlit app for changes to take effect.

## Training from Feedback

The Council of AI includes a machine learning pipeline to train response quality ranking models from user feedback.

### How It Works

1. **Collect Feedback**: As users rate agent responses (1-5 stars) and select the best response, this data is stored in SQLite
2. **Generate Dataset**: Export feedback into training datasets with question-response pairs and ratings
3. **Train Model**: Use sentence embeddings and regression to predict response quality
4. **Evaluate**: Measure prediction accuracy and ranking performance

### Training a Model

After collecting feedback from several debate sessions:

```bash
# Train a ranking model
python -m app.training.train_ranker
```

This will:
- Generate a dataset from stored feedback (`data/response_dataset.csv`)
- Train a Ridge regression model on sentence embeddings
- Save the model to `models/ranker.joblib`
- Display training metrics (R², MAE)

**Requirements:**
- At least a few rated responses (30+ recommended for train/test split)
- Uses `all-MiniLM-L6-v2` for embeddings (384 dimensions)
- Ridge regression for rating prediction (1-5 scale)

### Evaluating the Model

After training, evaluate model performance:

```bash
# Run evaluation
python -m app.training.evaluate
```

This will:
- Load the trained model
- Test on feedback data
- Calculate metrics:
  - **MAE (Mean Absolute Error)**: How far off predictions are
  - **R² Score**: Model fit quality
  - **Top-1 Accuracy**: % of times best response is ranked first
- Save report to `reports/evaluation.json`

### Example Output

**Training:**
```
Training Response Quality Ranker
============================================================
Found 45 responses with ratings
Train R²:     0.7234
Test R²:      0.6821
Train MAE:    0.4521
Test MAE:     0.5123
✅ Model saved to: models/ranker.joblib
```

**Evaluation:**
```
Model Evaluation
============================================================
Rating Prediction Metrics:
   MAE:  0.5123
   RMSE: 0.6543
   R²:   0.6821

Ranking Accuracy Metrics:
   Top-1 Accuracy: 75.00% (9/12)
```

### Using the Model

The trained model powers the **Personalization** feature:
1. Enable "Personalization ✓" checkbox in the UI (appears when model exists)
2. Run a debate - responses are automatically reordered by predicted preference
3. UI shows: `🎯 Predicted preference order: Analyst → Coach → Empath → Skeptic`
4. Judge receives note like: *"User tends to prefer analytical and data-driven responses"*

**Benefits:**
- Saves time by surfacing your preferred response styles first
- Judge's synthesis accounts for your preferences
- Continuously improves as you provide more feedback

**Privacy:** All ML training happens locally - no data leaves your machine.

## Training Loop & Metrics

### Complete Feedback→Training→Deployment Loop

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. USE: Ask questions, read agent responses                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. FEEDBACK: Rate responses (1-5), select best                  │
│    → Stored in SQLite: data/council.db                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. EXPORT: Generate dataset from feedback                       │
│    → python -m app.training.train_ranker                        │
│    → Creates: data/response_dataset.csv                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. TRAIN: Fit Ridge regression on sentence embeddings           │
│    → Model: all-MiniLM-L6-v2 (384-dim) → Ridge(alpha=1.0)      │
│    → Metrics: R², MAE, Top-1 Accuracy                           │
│    → Saves: models/ranker.joblib                                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. EVALUATE: Test on held-out data                              │
│    → python -m app.training.evaluate                            │
│    → Saves: reports/evaluation.json                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 6. DEPLOY: Enable "Personalization" toggle in UI                │
│    → Automatically reorders responses by predicted quality      │
│    → Return to step 1 with improved experience                  │
└─────────────────────────────────────────────────────────────────┘
```

### Key Metrics Explained

**R² Score (Coefficient of Determination)**
- Measures how well the model fits the data
- Range: -∞ to 1.0 (1.0 = perfect fit)
- **Good**: R² > 0.6
- **Excellent**: R² > 0.8

**MAE (Mean Absolute Error)**
- Average distance between prediction and actual rating
- Range: 0 to 4 (for 1-5 scale)
- **Good**: MAE < 0.7 (predictions within ±0.7 stars on average)
- **Excellent**: MAE < 0.5

**Top-1 Accuracy**
- How often the model ranks the actual best response first
- Range: 0% to 100%
- **Good**: > 60%
- **Excellent**: > 75%

### Minimum Data Requirements

- **Bare minimum**: 10 rated responses (will use cross-validation)
- **Recommended**: 30+ responses (enables train/test split)
- **Optimal**: 50+ responses from diverse questions
- **Pro tip**: Rate all 4 agents for each debate to maximize data efficiency

## Project Structure

```
council-of-ai/
├── app/
│   ├── ui.py                    # Streamlit UI
│   ├── demo_seed.py             # Demo data generator (no LLM)
│   ├── council/                 # Core debate system
│   │   ├── agents.py            # Agent implementations & configs
│   │   ├── orchestrator.py      # Debate orchestration logic
│   │   ├── llm.py               # LLM provider abstraction
│   │   ├── prompts.py           # System prompts for agents
│   │   └── schema.py            # Pydantic data models
│   ├── feedback/                # Feedback system
│   │   ├── store.py             # SQLite storage backend
│   │   └── dataset.py           # Dataset generation from feedback
│   ├── training/                # Model training
│   │   ├── train_ranker.py      # Train ranking models
│   │   └── evaluate.py          # Evaluation metrics
│   └── utils/                   # Utilities
│       └── text.py              # Text processing helpers
├── data/                        # Data storage (gitignored)
│   ├── council.db               # SQLite database
│   └── *.csv                    # Generated datasets
├── models/                      # Trained models (gitignored)
│   └── ranker.joblib            # Trained response ranker
├── reports/                     # Evaluation reports (gitignored)
│   └── evaluation.json          # Latest eval metrics
├── tests/                       # Unit tests
│   ├── __init__.py
│   └── test_store.py            # Storage backend tests
├── .env.example                 # Environment template (commit this)
├── .env                         # Your secrets (NEVER commit)
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies
├── Makefile                     # Build automation
├── README.md                    # This file
└── LICENSE                      # MIT License
```

## Roadmap

### ✅ Completed (v1.0)
- [x] Multi-agent debate system with 4 specialized agents
- [x] DeepSeek and Ollama LLM provider support
- [x] Streamlit UI with debate visualization
- [x] SQLite feedback storage
- [x] Response quality ranking model training
- [x] Personalization based on trained models
- [x] Comprehensive test suite
- [x] Demo data seeder

### 🚧 In Progress (v1.1)
- [ ] Web search integration for fact-based debates
- [ ] Export debate transcripts as Markdown/PDF
- [ ] Agent performance dashboard (win rates, avg ratings)
- [ ] Multi-user support with user-specific models

### 🎯 Planned (v1.2+)

**Enhanced Personalization**
- [ ] Explain predictions: "You prefer X because..."
- [ ] Confidence scores for rankings
- [ ] Active learning: Ask for feedback when uncertain
- [ ] A/B test personalization impact

**Agent Improvements**
- [ ] Custom agent creation via UI
- [ ] Configurable agent personalities
- [ ] Memory across debates (RAG-based)
- [ ] Agent collaboration (not just debate)

**Deployment & Scaling**
- [ ] Docker containerization
- [ ] REST API for programmatic access
- [ ] Batch processing for multiple questions
- [ ] Integration with Slack/Discord bots

**Advanced Features**
- [ ] Multi-modal support (images, PDFs as context)
- [ ] Debate branching: "What if Agent X's point was explored?"
- [ ] Consensus detection: Auto-end debate when agreement reached
- [ ] Adversarial rounds: Red team vs. Blue team format

**Analytics**
- [ ] Question clustering: Find similar past debates
- [ ] Agent style drift detection over time
- [ ] Topic performance analysis (e.g., "Tech debates vs. Lifestyle")
- [ ] Cost tracking per debate (for cloud LLMs)

### 🤝 Contributing

Want to contribute? Check issues tagged `good-first-issue` or:
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes with tests
4. Run tests: `pytest tests/ -v`
5. Submit a pull request

**Areas we'd love help with:**
- Additional LLM providers (Anthropic, Gemini, OpenAI)
- UI/UX improvements
- Documentation and tutorials
- Performance optimizations
- Bug reports and fixes

## Troubleshooting

### DeepSeek Connection Issues
```bash
# Test connection
python -m app.council.llm

# Common issues:
# - Invalid API key → Check .env DEEPSEEK_API_KEY
# - Rate limiting → Wait 60s and retry
# - Network errors → Check firewall/proxy
```

### Ollama Not Responding
```bash
# Check if Ollama is running
curl http://localhost:11434/api/version

# Restart Ollama service
# macOS: brew services restart ollama
# Linux: systemctl restart ollama
# Windows: Restart Ollama from Start menu
```

### Model Training Fails
```bash
# Check if you have feedback data
python -c "from app.feedback.store import list_recent_runs; print(len(list_recent_runs()))"

# Generate demo data if needed
python app/demo_seed.py

# Ensure dependencies installed
pip install sentence-transformers scikit-learn joblib
```

### Tests Failing
```bash
# Install test dependencies
pip install pytest

# Run with verbose output
pytest tests/ -v

# Run specific test
pytest tests/test_store.py::test_save_run -v
```

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- **LLM Providers**: DeepSeek for powerful reasoning, Ollama for local privacy
- **UI Framework**: Streamlit for rapid prototyping
- **ML Libraries**: sentence-transformers, scikit-learn for quality prediction
- **Inspiration**: Multi-agent debate systems in academic research

---

**Built with ❤️ for better AI conversations**
