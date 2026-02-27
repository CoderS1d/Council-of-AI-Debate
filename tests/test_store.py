"""
Tests for feedback storage backend
"""
import pytest
import os
import tempfile
import sqlite3
from datetime import datetime
from app.feedback import store
from app.council.schema import CouncilRun, AgentReply, DebateTurn


@pytest.fixture
def temp_db():
    """Create a temporary database for testing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        yield db_path


def test_init_db(temp_db):
    """Test database initialization"""
    store.init_db(temp_db)
    
    # Verify database file exists
    assert os.path.exists(temp_db)
    
    # Verify tables were created
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    assert "runs" in tables
    assert "feedback" in tables
    
    conn.close()


def test_save_run(temp_db):
    """Test saving a council run"""
    # Create a sample run
    run = CouncilRun(
        question="What is the meaning of life?",
        provider="ollama",
        model_map={"default": "llama3.1:8b"},
        agent_replies=[
            AgentReply(agent_name="Analyst", content="42"),
            AgentReply(agent_name="Skeptic", content="We don't know"),
        ],
        judge_final="The answer is subjective"
    )
    
    # Save it
    run_id = store.save_run(run, temp_db)
    
    # Verify it was saved
    assert run_id == run.run_id
    
    # Check database
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    cursor.execute("SELECT run_id, question, provider FROM runs WHERE run_id = ?", (run_id,))
    row = cursor.fetchone()
    conn.close()
    
    assert row is not None
    assert row[0] == run.run_id
    assert row[1] == "What is the meaning of life?"
    assert row[2] == "ollama"


def test_save_feedback(temp_db):
    """Test saving feedback for a run"""
    # First create and save a run
    run = CouncilRun(
        question="Test question",
        provider="ollama",
        model_map={},
        agent_replies=[
            AgentReply(agent_name="Analyst", content="Test"),
            AgentReply(agent_name="Coach", content="Test"),
        ]
    )
    store.save_run(run, temp_db)
    
    # Save feedback
    ratings = {
        "Analyst": 5,
        "Coach": 3
    }
    best_choice = "Analyst"
    
    store.save_feedback(run.run_id, ratings, best_choice, temp_db)
    
    # Verify feedback was saved
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    cursor.execute("SELECT item_name, rating, is_best FROM feedback WHERE run_id = ?", (run.run_id,))
    rows = cursor.fetchall()
    conn.close()
    
    assert len(rows) == 2
    
    # Check that Analyst has is_best=1 and rating=5
    analyst_row = [r for r in rows if r[0] == "Analyst"][0]
    assert analyst_row[1] == 5
    assert analyst_row[2] == 1
    
    # Check that Coach has is_best=0 and rating=3
    coach_row = [r for r in rows if r[0] == "Coach"][0]
    assert coach_row[1] == 3
    assert coach_row[2] == 0


def test_load_run(temp_db):
    """Test loading a run from database"""
    # Create and save a run
    original_run = CouncilRun(
        question="How does AI work?",
        provider="deepseek",
        model_map={"default": "deepseek-reasoner"},
        agent_replies=[
            AgentReply(agent_name="Analyst", content="Through neural networks"),
            AgentReply(agent_name="Empath", content="It learns from data"),
        ],
        debate_log=[
            DebateTurn(turn_index=1, speaker="Analyst", content="I disagree", targets=["Empath"])
        ],
        judge_final="AI uses machine learning algorithms"
    )
    
    store.save_run(original_run, temp_db)
    
    # Load it back
    loaded_run = store.load_run(original_run.run_id, temp_db)
    
    # Verify it matches
    assert loaded_run is not None
    assert loaded_run.run_id == original_run.run_id
    assert loaded_run.question == "How does AI work?"
    assert loaded_run.provider == "deepseek"
    assert len(loaded_run.agent_replies) == 2
    assert loaded_run.agent_replies[0].agent_name == "Analyst"
    assert loaded_run.agent_replies[1].agent_name == "Empath"
    assert len(loaded_run.debate_log) == 1
    assert loaded_run.judge_final == "AI uses machine learning algorithms"


def test_load_nonexistent_run(temp_db):
    """Test loading a run that doesn't exist"""
    store.init_db(temp_db)
    loaded_run = store.load_run("nonexistent-id", temp_db)
    assert loaded_run is None


def test_list_recent_runs(temp_db):
    """Test listing recent runs"""
    # Create multiple runs
    for i in range(5):
        run = CouncilRun(
            question=f"Question {i}",
            provider="ollama",
            model_map={}
        )
        store.save_run(run, temp_db)
    
    # List recent runs
    recent = store.list_recent_runs(limit=3, db_path=temp_db)
    
    assert len(recent) == 3
    assert all("run_id" in r for r in recent)
    assert all("question" in r for r in recent)
    
    # Verify order (most recent first)
    assert recent[0]["question"] == "Question 4"
    assert recent[1]["question"] == "Question 3"
    assert recent[2]["question"] == "Question 2"


def test_save_feedback_with_judge_as_best(temp_db):
    """Test saving feedback when Judge is selected as best"""
    run = CouncilRun(
        question="Test question",
        provider="ollama",
        model_map={},
        agent_replies=[
            AgentReply(agent_name="Analyst", content="Test"),
        ]
    )
    store.save_run(run, temp_db)
    
    # Save feedback with Judge as best (not in ratings)
    ratings = {"Analyst": 4}
    best_choice = "Judge"
    
    store.save_feedback(run.run_id, ratings, best_choice, temp_db)
    
    # Verify both entries exist
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    cursor.execute("SELECT item_name, is_best FROM feedback WHERE run_id = ?", (run.run_id,))
    rows = cursor.fetchall()
    conn.close()
    
    assert len(rows) == 2
    
    # Judge should have is_best=1
    judge_row = [r for r in rows if r[0] == "Judge"][0]
    assert judge_row[1] == 1
    
    # Analyst should have is_best=0
    analyst_row = [r for r in rows if r[0] == "Analyst"][0]
    assert analyst_row[1] == 0
