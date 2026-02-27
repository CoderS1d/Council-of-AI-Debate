<div align="center">

# 🧠 Council of AI

### *Where AI Agents Debate, You Decide*

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A sophisticated multi-agent AI debate system that leverages diverse perspectives to produce nuanced, well-reasoned answers. Watch specialized AI agents challenge each other, then choose your preferred response style through machine learning personalization.

[Features](#-features) • [Screenshots](#-screenshots) • [Installation](#-installation) • [Usage](#-usage) • [Training](#-training-from-feedback) • [Architecture](#-architecture) • [Roadmap](#-roadmap)

</div>

---

## 🎯 Features

### 🤖 Multi-Agent Debate System
- **4 Specialized Agents**: Analyst (🧠 data-driven), Skeptic (🪓 critical), Coach (🧭 practical), Empath (💛 human-centered)
- **Structured Debate Flow**: Initial responses → Multi-round debate → Judge synthesis
- **Dynamic Targeting**: Agents can address specific other agents during debate rounds
- **Real-time Visualization**: Watch the debate unfold with agent emojis and turn tracking

### ⚖️ Judge Synthesis
- Impartial judge agent evaluates all perspectives
- Synthesizes a balanced final answer with citations
- Provides actionable "Next Steps" and "Key Risks"
- Considers strengths and weaknesses of each viewpoint

### 🔌 Dual LLM Support
- **DeepSeek**: Cloud-based reasoning models with extended chain-of-thought
- **Ollama**: Privacy-first local LLM execution (llama3.1, mistral, phi3, etc.)
- Easy provider switching via UI or environment variables
- OpenAI-compatible API interfaces

### 🎨 Interactive UI with Dark Theme
- Modern, polished Streamlit interface with purple/navy gradient design
- Two-column layout: Responses (left) + Debate Log with filtering (right)
- Real-time debate visualization with speaker targeting
- Artifact generation (action checklists, study notes, tweet summaries)
- History sidebar for browsing past debates
- Full keyboard navigation and accessibility support

### 📊 Feedback & Learning
- Rate agent responses (1-5 stars) with visual sliders
- Select overall best answer from standardized options
- SQLite storage for all debates and feedback
- Toast notifications and timestamps for saved feedback
- Export datasets for training custom ranking models

### 🎯 Personalized Rankings (ML-Powered)
- Train models on your feedback patterns
- Automatic response reordering based on predicted quality
- Judge receives context about user style preferences
- Toggle personalization on/off in UI
- Privacy-first: All ML training happens locally

---

## 📸 Screenshots

### Main Interface
<img src="docs/screenshots/Screenshot%202026-02-26%20190622.png" alt="Council of AI - Main Interface" width="100%"/>

*Clean, modern UI with header cards, settings sidebar, question input, and live debate log with agent filtering*

### Agent Responses with Personalization
<img src="docs/screenshots/Screenshot%202026-02-26%20190700.png" alt="Agent Responses" width="100%"/>

*Predicted preference order shown above responses: "Skeptic → Analyst → Empath → Coach"*

### Judge's Final Answer
<img src="docs/screenshots/Screenshot%202026-02-26%20190717.png" alt="Judge's Final Answer" width="100%"/>

*Comprehensive synthesis with Next Actions and Key Risks in a gradient-highlighted card*

### Artifact Generator
<img src="docs/screenshots/Screenshot%202026-02-26%20190729.png" alt="Generate Artifact" width="100%"/>

*Create action checklists, study notes, or tweet summaries from debate results*

### Feedback Collection
<img src="docs/screenshots/Screenshot%202026-02-26%20190744.png" alt="Save Feedback" width="100%"/>

*Intuitive feedback interface with rating sliders and horizontal radio selection for best response*

---

## 🏗️ Architecture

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

---

## 🚀 Installation

### Prerequisites
- Python 3.9 or higher
- One of: DeepSeek API key OR Ollama installed locally

### Quick Start

#### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/council-of-ai.git
cd council-of-ai
```

#### 2. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

Or use the Makefile:
```bash
make venv
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

Or:
```bash
make install
```

#### 4. Configure Environment

Copy `.env.example` to `.env` and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env` to set your API keys and preferences:

```env
# Choose your LLM provider
DEFAULT_PROVIDER=ollama  # or "deepseek"

# DeepSeek Configuration (if using cloud)
DEEPSEEK_API_KEY=your_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEFAULT_MODEL_DEEPSEEK=deepseek-reasoner

# Ollama Configuration (if using local)
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_MODEL_OLLAMA=llama3.1:8b
```

#### 5. Run the Application
```bash
streamlit run app/ui.py
```

Or:
```bash
make run
```

The UI will open in your browser at `http://localhost:8501`

---

## 💡 Usage

### Quick Demo (No API Keys Required)

Want to try the UI without setting up LLM providers? Use the demo seed script:

```bash
python app/demo_seed.py
streamlit run app/ui.py
```

This inserts 3 realistic debate runs with feedback. Check the history sidebar!

### Basic Workflow

1. **Ask a Question**  
   Type your question in the "Ask the Council" text area

2. **Choose Settings** (Sidebar)  
   - Provider: ollama or deepseek
   - Model: Your preferred model
   - Temperature: 0.0 (deterministic) to 1.2 (creative)
   - Debate Rounds: 1-3 rounds of back-and-forth

3. **Run Debate**  
   Click "🚀 Run Council Debate" and watch agents discuss

4. **Review Results**  
   - **Agent Responses**: Collapsible sections for each agent
   - **Judge's Answer**: Synthesized conclusion with action items
   - **Debate Log**: Full conversation with filtering by agent

5. **Generate Artifacts**  
   Convert debate into actionable formats:
   - Action Checklist (task list)
   - Study Notes (key concepts)
   - Tweet Summary (shareable)

6. **Provide Feedback**  
   - Rate each agent response (1-5 stars)
   - Select overall best response
   - Click "💾 Save Feedback" to store data

7. **Enable Personalization**  
   After 10+ feedback entries, train a ranking model:
   ```bash
   python -m app.training.train_ranker
   ```
   
   Then toggle "✨ Personalization" in the sidebar to see responses sorted by your preferences!

### Advanced Features

#### Debate Log Filtering
Use the dropdown above the debate log to filter by specific agents:
- "All" - Show complete conversation
- "Analyst only" - See 🧠 Analyst's turns
- "Skeptic only" - See 🪓 Skeptic's turns
- "Coach only" - See 🧭 Coach's turns
- "Empath only" - See 💛 Empath's turns

#### History Navigation
Click any run in the History sidebar to reload:
- View past debates
- See agent responses
- Review judge's synthesis
- Continue with artifacts/feedback

---

## 🎓 Training from Feedback

The Council of AI includes a complete machine learning pipeline to learn your preferences.

### Training Loop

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
│ 3. TRAIN: Run training script                                   │
│    → python -m app.training.train_ranker                        │
│    → Creates models/ranker.joblib                               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. EVALUATE: Check model performance                            │
│    → python -m app.training.evaluate                            │
│    → Metrics: R², MAE, Top-1 Accuracy                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. DEPLOY: Enable "Personalization" toggle in UI                │
│    → Responses automatically reordered by predicted quality     │
└─────────────────────────────────────────────────────────────────┘
```

### Training Commands

**Train a model:**
```bash
python -m app.training.train_ranker
```

**Evaluate performance:**
```bash
python -m app.training.evaluate
```

**Export dataset:**
```bash
python -m app.feedback.dataset --output data/my_feedback.csv
```

### Understanding Metrics

| Metric | Description | Good | Excellent |
|--------|-------------|------|-----------|
| **R² Score** | Model fit quality (0-1) | > 0.6 | > 0.8 |
| **MAE** | Avg error in rating prediction | < 0.7 | < 0.5 |
| **Top-1 Accuracy** | % best response ranked first | > 60% | > 75% |

### Minimum Data Requirements

- **Bare minimum**: 10 rated responses
- **Recommended**: 30+ responses  
- **Optimal**: 50+ responses from diverse questions
- **Pro tip**: Rate all 4 agents per debate to maximize data efficiency

---

## 🔧 LLM Providers

### DeepSeek (Cloud)

**Setup:**
1. Sign up at [platform.deepseek.com](https://platform.deepseek.com)
2. Generate API key
3. Add to `.env`:
   ```env
   DEFAULT_PROVIDER=deepseek
   DEEPSEEK_API_KEY=your_key_here
   DEFAULT_MODEL_DEEPSEEK=deepseek-reasoner
   ```

**Available Models:**
- `deepseek-chat` - Fast general-purpose
- `deepseek-reasoner` - Advanced reasoning with CoT

### Ollama (Local)

**Setup:**
1. Install Ollama from [ollama.ai](https://ollama.ai)
2. Pull a model:
   ```bash
   ollama pull llama3.1:8b
   ```
3. Add to `.env`:
   ```env
   DEFAULT_PROVIDER=ollama
   DEFAULT_MODEL_OLLAMA=llama3.1:8b
   ```

**Recommended Models:**
- `llama3.1:8b` - Balanced (5GB RAM)
- `llama3.1:70b` - Powerful (40GB RAM)
- `mistral` - Fast alternative
- `phi3` - Lightweight (2GB RAM)

---

## 🗂️ Project Structure

```
council-of-ai/
├── app/
│   ├── ui.py                    # Streamlit UI
│   ├── demo_seed.py             # Demo data generator
│   ├── council/                 # Core debate system
│   │   ├── agents.py            # Agent configs
│   │   ├── orchestrator.py      # Debate orchestration
│   │   ├── llm.py               # LLM abstraction
│   │   ├── prompts.py           # System prompts
│   │   └── schema.py            # Data models
│   ├── feedback/                # Feedback system
│   │   ├── store.py             # SQLite backend
│   │   └── dataset.py           # Dataset generation
│   ├── training/                # ML training
│   │   ├── train_ranker.py      # Train models
│   │   └── evaluate.py          # Evaluation
│   └── utils/
│       └── text.py              # Text utilities
├── data/                        # SQLite DB (gitignored)
├── models/                      # Trained models (gitignored)
├── docs/screenshots/            # UI screenshots
├── tests/                       # Unit tests
├── .streamlit/                  # Streamlit config
│   └── config.toml             # Dark theme settings
├── .env.example                 # Environment template
├── requirements.txt             # Dependencies
├── Makefile                     # Build automation
└── README.md                    # This file
```

---

## 🧪 Testing

Run the test suite:

```bash
make test
```

Or manually:
```bash
pytest tests/ -v
```

For quick test run:
```bash
pytest -q
```

**Test Coverage:**
- ✅ Feedback storage (save/load/list)
- ✅ CouncilRun serialization
- ✅ Database initialization
- ✅ Edge cases (Judge as best response)

---

## 🔒 Security Best Practices

### Never Commit Secrets
- ✅ `.env` is in `.gitignore` - keep it that way
- ❌ Never commit API keys, even in example files
- ⚠️ Be careful with screenshots showing `.env` contents

### Rotate Keys Regularly
- **DeepSeek API keys**: Rotate every 90 days
- Use separate keys for dev/prod environments
- Revoke unused keys immediately

### Local Development
- Prefer Ollama for testing to avoid API costs
- Use DeepSeek only for cloud reasoning
- Never share your `.env` file

### Production Deployment
- Use environment variables or secret management services
- Never hardcode credentials
- Implement key rotation without downtime
- Monitor usage for anomalies

---

## 🗺️ Roadmap

### ✅ Completed (v1.0)
- [x] Multi-agent debate system with 4 specialized agents
- [x] DeepSeek and Ollama LLM provider support
- [x] Modern Streamlit UI with dark theme
- [x] SQLite feedback storage
- [x] Response quality ranking model training
- [x] Personalization based on trained models
- [x] Comprehensive test suite
- [x] Demo data seeder
- [x] Debate log filtering by agent
- [x] Toast notifications for feedback
- [x] Artifact generation (checklists, notes, summaries)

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

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** with tests
4. **Run tests**: `pytest tests/ -v`
5. **Commit**: `git commit -m 'Add amazing feature'`
6. **Push**: `git push origin feature/amazing-feature`
7. **Submit a Pull Request**

**Areas we'd love help with:**
- Additional LLM providers (Anthropic, Gemini, OpenAI)
- UI/UX improvements and accessibility
- Documentation and tutorials
- Performance optimizations
- Bug reports and fixes

Check issues tagged `good-first-issue` to get started!

---

## 🐛 Troubleshooting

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
# Windows: Restart from Start menu
```

### Model Training Fails
```bash
# Check feedback data
python -c "from app.feedback.store import list_recent_runs; print(len(list_recent_runs()))"

# Generate demo data
python app/demo_seed.py

# Ensure dependencies
pip install sentence-transformers scikit-learn joblib
```

### Streamlit Widget Key Errors
- All keys are now namespaced with `k()` helper
- If you see duplicate key errors, check for custom modifications
- Reset to clean state: `git checkout app/ui.py`

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LLM Providers**: DeepSeek for powerful reasoning, Ollama for local privacy
- **UI Framework**: Streamlit for rapid prototyping
- **ML Libraries**: sentence-transformers, scikit-learn for quality prediction
- **Inspiration**: Multi-agent debate systems in academic research
- **Community**: All contributors and users providing valuable feedback

---

<div align="center">

**Built with ❤️ for better AI conversations**

[Report Bug](https://github.com/yourusername/council-of-ai/issues) • [Request Feature](https://github.com/yourusername/council-of-ai/issues) • [Documentation](https://github.com/yourusername/council-of-ai/wiki)

</div>
