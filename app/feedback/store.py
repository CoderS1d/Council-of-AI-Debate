"""
Storage backend for council debate feedback
"""
import sqlite3
import json
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path


def init_db(db_path: str = "data/council.db"):
    """
    Initialize the database with required tables
    
    Args:
        db_path: Path to SQLite database file
    """
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Table for storing complete runs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            ts TEXT NOT NULL,
            question TEXT NOT NULL,
            provider TEXT,
            model TEXT,
            payload_json TEXT NOT NULL
        )
    """)
    
    # Table for storing feedback on individual items
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            ts TEXT NOT NULL,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            rating INTEGER,
            is_best INTEGER DEFAULT 0,
            FOREIGN KEY (run_id) REFERENCES runs (run_id)
        )
    """)
    
    conn.commit()
    conn.close()


def save_run(council_run, db_path: str = "data/council.db") -> str:
    """
    Save a CouncilRun to the database
    
    Args:
        council_run: CouncilRun object
        db_path: Path to SQLite database file
        
    Returns:
        run_id of the saved run
    """
    init_db(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Serialize the entire run to JSON
    payload_json = council_run.model_dump_json()
    
    # Extract key fields
    run_id = council_run.run_id
    ts = council_run.created_at.isoformat() if council_run.created_at else datetime.now().isoformat()
    question = council_run.question
    provider = council_run.provider
    model = council_run.model_map.get("default", "unknown") if council_run.model_map else "unknown"
    
    # Insert or replace
    cursor.execute("""
        INSERT OR REPLACE INTO runs (run_id, ts, question, provider, model, payload_json)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (run_id, ts, question, provider, model, payload_json))
    
    conn.commit()
    conn.close()
    
    return run_id


def save_feedback(run_id: str, ratings_dict: Dict[str, int], best_choice: str, 
                 db_path: str = "data/council.db"):
    """
    Save feedback for a run
    
    Args:
        run_id: ID of the run
        ratings_dict: Dict mapping agent names to ratings (1-5)
        best_choice: Name of the best agent/judge
        db_path: Path to SQLite database file
    """
    init_db(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    ts = datetime.now().isoformat()
    
    # Save ratings for each agent
    for agent_name, rating in ratings_dict.items():
        is_best = 1 if agent_name == best_choice else 0
        
        cursor.execute("""
            INSERT INTO feedback (run_id, ts, item_type, item_name, rating, is_best)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (run_id, ts, "agent", agent_name, rating, is_best))
    
    # If best_choice is Judge (not in ratings_dict), add it separately
    if best_choice not in ratings_dict:
        cursor.execute("""
            INSERT INTO feedback (run_id, ts, item_type, item_name, rating, is_best)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (run_id, ts, "judge", best_choice, None, 1))
    
    conn.commit()
    conn.close()


def list_recent_runs(limit: int = 10, db_path: str = "data/council.db") -> List[Dict]:
    """
    List recent runs with summary information
    
    Args:
        limit: Maximum number of runs to return
        db_path: Path to SQLite database file
        
    Returns:
        List of run summaries (dicts with run_id, ts, question, provider, model)
    """
    init_db(db_path)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT run_id, ts, question, provider, model
        FROM runs
        ORDER BY ts DESC
        LIMIT ?
    """, (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def load_run(run_id: str, db_path: str = "data/council.db"):
    """
    Load a CouncilRun from the database
    
    Args:
        run_id: ID of the run to load
        db_path: Path to SQLite database file
        
    Returns:
        CouncilRun object or None if not found
    """
    init_db(db_path)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT payload_json
        FROM runs
        WHERE run_id = ?
    """, (run_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        from ..council.schema import CouncilRun
        payload = json.loads(row["payload_json"])
        return CouncilRun(**payload)
    
    return None


def get_feedback_for_run(run_id: str, db_path: str = "data/council.db") -> List[Dict]:
    """
    Get all feedback for a specific run
    
    Args:
        run_id: ID of the run
        db_path: Path to SQLite database file
        
    Returns:
        List of feedback records
    """
    init_db(db_path)
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT *
        FROM feedback
        WHERE run_id = ?
        ORDER BY ts DESC
    """, (run_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
