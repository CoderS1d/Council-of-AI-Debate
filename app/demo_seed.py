"""
Demo seed script - Insert fake council runs and feedback for demonstration
No LLM calls required - creates realistic sample data
"""
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.council.schema import CouncilRun, AgentReply, DebateTurn
from app.feedback import store


def create_demo_run_1() -> CouncilRun:
    """Create a demo run about learning programming"""
    run = CouncilRun(
        question="Should I learn Python or JavaScript first as a beginner?",
        provider="ollama",
        model_map={"default": "llama3.1:8b"},
        agent_replies=[
            AgentReply(
                agent_name="Analyst",
                content="From a data perspective, Python has a gentler learning curve with more readable syntax. "
                       "Stack Overflow's 2025 survey shows 67% of beginners find Python easier to grasp initially. "
                       "Python's versatility spans data science, automation, and web development, making it a strong first choice."
            ),
            AgentReply(
                agent_name="Skeptic",
                content="But let's challenge that assumption. JavaScript is unavoidable if you want to build anything for the web. "
                       "Learning it first means immediate feedback through browser DevTools, which is crucial for beginners. "
                       "Python's indentation-based syntax can be frustrating for those coming from other backgrounds."
            ),
            AgentReply(
                agent_name="Coach",
                content="Here's my practical take: Start with Python. Build a simple automation script or data analysis project "
                       "within your first week. The quick wins will keep you motivated. Once you understand core programming "
                       "concepts (variables, loops, functions), transitioning to JavaScript becomes much easier."
            ),
            AgentReply(
                agent_name="Empath",
                content="I hear your uncertainty, and that's completely normal. What matters most is *your* goals and interests. "
                       "Are you drawn to data analysis or automation? Go Python. Passionate about web development and interactive UIs? "
                       "JavaScript might resonate more. Either way, you're not locked in—learning one makes the other easier."
            ),
        ],
        debate_log=[
            DebateTurn(
                turn_index=1,
                speaker="Skeptic",
                content="Analyst, you're overemphasizing survey data. Real-world necessity matters more than 'ease'. "
                       "JavaScript runs on every browser—that's a billion+ devices. Python requires installation.",
                targets=["Analyst"]
            ),
            DebateTurn(
                turn_index=2,
                speaker="Coach",
                content="Skeptic raises a good point about accessibility, but installation is a one-time 5-minute task. "
                       "The learning curve and early project success rate matter far more for retention.",
                targets=["Skeptic"]
            ),
            DebateTurn(
                turn_index=3,
                speaker="Analyst",
                content="Let me add nuance: If the goal is web development, JavaScript makes sense. For everything else—"
                       "data, automation, scripting, backend—Python's ecosystem is unmatched for beginners.",
                targets=["Skeptic"]
            ),
            DebateTurn(
                turn_index=4,
                speaker="Empath",
                content="I appreciate both perspectives. Can we agree that both are excellent choices, and the 'best' one "
                       "depends on personal goals and immediate project interests?",
                targets=["Analyst", "Skeptic", "Coach"]
            ),
        ],
        judge_final="**Final Recommendation: Start with Python**\n\n"
                   "After weighing all perspectives, Python emerges as the better first language for most beginners:\n\n"
                   "1. **Lower barrier to entry**: More readable syntax reduces cognitive load\n"
                   "2. **Versatile applications**: Data, automation, web, ML—widest beginner-friendly ecosystem\n"
                   "3. **Better learning resources**: More beginner-focused tutorials and community support\n\n"
                   "**Important caveat**: If your primary goal is front-end web development, learn JavaScript first. "
                   "For all other paths (data science, backend, automation, general programming), Python provides a gentler, "
                   "more versatile foundation.\n\n"
                   "Whichever you choose, remember: learning your second language is 10x easier than your first.",
        created_at=datetime.now() - timedelta(days=2)
    )
    run.completed_at = run.created_at + timedelta(minutes=3)
    return run


def create_demo_run_2() -> CouncilRun:
    """Create a demo run about remote work"""
    run = CouncilRun(
        question="Is remote work better than office work for productivity?",
        provider="deepseek",
        model_map={"default": "deepseek-reasoner"},
        agent_replies=[
            AgentReply(
                agent_name="Analyst",
                content="Meta-analysis of 42 studies (2020-2025) shows remote workers are 13% more productive on average, "
                       "primarily due to fewer interruptions and no commute time. However, this varies significantly by "
                       "role type and individual work style preferences."
            ),
            AgentReply(
                agent_name="Skeptic",
                content="Those studies likely suffer from selection bias—people who thrive remotely chose to stay remote. "
                       "What about collaboration costs? Innovation often happens in spontaneous hallway conversations. "
                       "We're trading short-term efficiency for long-term creativity decline."
            ),
            AgentReply(
                agent_name="Coach",
                content="The real answer is hybrid. I've seen teams implement '3-2-2' schedules: 3 days remote for deep work, "
                       "2 office days for collaboration and meetings. This balances focused productivity with team cohesion. "
                       "Mandate matters less than intentional design of work modes."
            ),
            AgentReply(
                agent_name="Empath",
                content="Productivity metrics miss the human element. Some people feel isolated remotely; others have more "
                       "energy without commutes and office politics. Parents gain flexibility. Others struggle with boundaries. "
                       "The 'better' option is deeply personal and context-dependent."
            ),
        ],
        debate_log=[
            DebateTurn(
                turn_index=1,
                speaker="Analyst",
                content="Skeptic, the selection bias concern is addressed in longitudinal studies where same workers were "
                       "tracked pre- and post-remote transition. Their productivity increased 9-15% on average.",
                targets=["Skeptic"]
            ),
            DebateTurn(
                turn_index=2,
                speaker="Skeptic",
                content="Fair point, but those studies measure output, not innovation quality. Can you measure 'ideas that "
                       "never happened' because of lack of spontaneous interaction?",
                targets=["Analyst"]
            ),
        ],
        judge_final="**Verdict: It Depends on Role and Individual**\n\n"
                   "Remote work *can* boost productivity, but the effect varies significantly:\n\n"
                   "**Remote work wins for:**\n"
                   "- Deep work roles (coding, writing, data analysis)\n"
                   "- People with long commutes or families needing flexibility\n"
                   "- Tasks requiring uninterrupted focus\n\n"
                   "**Office work wins for:**\n"
                   "- Early-career learning (mentorship, observation)\n"
                   "- Creative collaboration and brainstorming\n"
                   "- Roles requiring physical presence or equipment\n\n"
                   "**Best approach**: Hybrid models that intentionally design when to be together vs. apart. "
                   "The goal isn't maximizing either—it's matching work mode to task type and individual needs.",
        created_at=datetime.now() - timedelta(days=1)
    )
    run.completed_at = run.created_at + timedelta(minutes=4)
    return run


def create_demo_run_3() -> CouncilRun:
    """Create a demo run about AI learning"""
    run = CouncilRun(
        question="What's the best way to learn AI and machine learning in 2026?",
        provider="ollama",
        model_map={"default": "llama3.1:8b"},
        agent_replies=[
            AgentReply(
                agent_name="Analyst",
                content="Start with foundations: Andrew Ng's ML course on Coursera remains gold standard. Then fast.ai for "
                       "practical deep learning. Supplement with Kaggle competitions for hands-on experience. "
                       "Expect 6-9 months to job-ready competency with 10-15 hours/week."
            ),
            AgentReply(
                agent_name="Skeptic",
                content="Everyone recommends the same tired courses from 2017. The field evolves too fast. Those teach you "
                       "yesterday's techniques. Better to learn by building with today's tools—Claude API, GPT-4, local LLMs. "
                       "Skip theory, learn by doing."
            ),
            AgentReply(
                agent_name="Coach",
                content="Both approaches have merit. My recommendation: 60% building projects, 40% theory. Start with a real "
                       "problem you want to solve—customer churn prediction, image classifier, chatbot. Learn concepts "
                       "just-in-time as your project needs them. Theory without application is forgotten quickly."
            ),
            AgentReply(
                agent_name="Empath",
                content="Don't feel overwhelmed by the hype. AI/ML is vast—you don't need to learn everything. Are you drawn "
                       "to NLP? Computer vision? Recommendation systems? Pick one area, go deep, then expand. "
                       "Comparison with others will burn you out. Focus on consistent progress."
            ),
        ],
        debate_log=[],
        judge_final="**Recommended Learning Path:**\n\n"
                   "1. **Foundations (1-2 months)**: Complete 3Blue1Brown's neural network series + basic Python/NumPy\n"
                   "2. **Practical skills (3-4 months)**: fast.ai course + 2-3 Kaggle projects\n"
                   "3. **Build portfolio (ongoing)**: Create 2-3 substantial projects showcasing different skills\n"
                   "4. **Stay current (weekly)**: Follow research on Papers with Code, experiment with new models\n\n"
                   "**Key insight**: Theory and practice must interleave. Pure theory is boring; pure practice is shallow. "
                   "Alternate between learning concepts and applying them immediately.\n\n"
                   "**2026-specific advice**: Focus on prompting, fine-tuning, and RAG systems—these are the practical "
                   "skills most in-demand right now.",
        created_at=datetime.now() - timedelta(hours=3)
    )
    run.completed_at = run.created_at + timedelta(minutes=2)
    return run


def seed_demo_data():
    """Seed the database with demo runs and feedback"""
    print("=" * 60)
    print("Council of AI - Demo Data Seeder")
    print("=" * 60)
    print()
    
    # Ensure data directory exists
    Path("data").mkdir(exist_ok=True)
    
    db_path = "data/council.db"
    
    print(f"📂 Database: {db_path}")
    print()
    
    # Create demo runs
    runs = [
        create_demo_run_1(),
        create_demo_run_2(),
        create_demo_run_3(),
    ]
    
    print("💾 Saving demo runs...")
    for i, run in enumerate(runs, 1):
        store.save_run(run, db_path)
        print(f"  ✓ Run {i}: {run.question[:60]}...")
    
    print()
    print("⭐ Adding feedback ratings...")
    
    # Add feedback for run 1
    store.save_feedback(
        runs[0].run_id,
        ratings_dict={
            "Analyst": 4,
            "Skeptic": 3,
            "Coach": 5,
            "Empath": 4
        },
        best_choice="Coach",
        db_path=db_path
    )
    print(f"  ✓ Run 1: Coach rated best (5 stars)")
    
    # Add feedback for run 2
    store.save_feedback(
        runs[1].run_id,
        ratings_dict={
            "Analyst": 5,
            "Skeptic": 3,
            "Coach": 4,
            "Empath": 4
        },
        best_choice="Analyst",
        db_path=db_path
    )
    print(f"  ✓ Run 2: Analyst rated best (5 stars)")
    
    # Add feedback for run 3 (Judge chosen as best)
    store.save_feedback(
        runs[2].run_id,
        ratings_dict={
            "Analyst": 4,
            "Skeptic": 2,
            "Coach": 5,
            "Empath": 3
        },
        best_choice="Judge",
        db_path=db_path
    )
    print(f"  ✓ Run 3: Judge chosen as best")
    
    print()
    print("=" * 60)
    print("✅ Demo data seeded successfully!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Start UI: streamlit run app/ui.py")
    print("  2. Check history sidebar for 3 demo runs")
    print("  3. Train model: python -m app.training.train_ranker")
    print()


if __name__ == "__main__":
    seed_demo_data()
