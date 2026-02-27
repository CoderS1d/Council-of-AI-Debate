"""
Generate training datasets from feedback
"""
import json
import pandas as pd
from typing import List, Dict
from pathlib import Path
from . import store as feedback_store


class DatasetGenerator:
    """Generate training datasets from stored council runs"""
    
    def __init__(self, db_path: str = "data/council.db"):
        self.db_path = db_path
    
    def generate_response_dataset(self, output_path: str = "data/response_dataset.csv"):
        """
        Generate a dataset for training response quality models
        
        Format: question, response_text, agent_name, rating
        One row per (question, agent response, rating)
        """
        recent_runs = feedback_store.list_recent_runs(limit=1000, db_path=self.db_path)
        
        dataset = []
        
        for run_summary in recent_runs:
            run_id = run_summary["run_id"]
            
            # Load the full run
            council_run = feedback_store.load_run(run_id, db_path=self.db_path)
            if not council_run:
                continue
            
            # Get feedback for this run
            feedback_list = feedback_store.get_feedback_for_run(run_id, db_path=self.db_path)
            
            # Create a map of agent -> rating
            ratings_map = {}
            best_agent = None
            
            for fb in feedback_list:
                if fb["item_type"] == "agent":
                    ratings_map[fb["item_name"]] = fb["rating"]
                if fb["is_best"] == 1:
                    best_agent = fb["item_name"]
            
            # Add each agent response with its rating
            for reply in council_run.agent_replies:
                if reply.agent_name in ratings_map:
                    dataset.append({
                        "run_id": run_id,
                        "question": council_run.question,
                        "response_text": reply.content,
                        "agent_name": reply.agent_name,
                        "rating": ratings_map[reply.agent_name],
                        "is_best": 1 if reply.agent_name == best_agent else 0
                    })
            
            # Add judge response if it has feedback
            if council_run.judge_final and best_agent == "Judge":
                dataset.append({
                    "run_id": run_id,
                    "question": council_run.question,
                    "response_text": council_run.judge_final,
                    "agent_name": "Judge",
                    "rating": None,
                    "is_best": 1
                })
        
        if dataset:
            df = pd.DataFrame(dataset)
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False)
            return output_path, len(dataset)
        
        return None, 0
    
    def generate_pairwise_preferences(self, output_path: str = "data/pairwise_prefs.csv"):
        """
        Generate pairwise preference dataset from best_choice feedback
        
        Format: question, winner_text, loser_text, winner_name, loser_name
        For each run, create pairs where best_choice is preferred over others
        """
        recent_runs = feedback_store.list_recent_runs(limit=1000, db_path=self.db_path)
        
        pairs = []
        
        for run_summary in recent_runs:
            run_id = run_summary["run_id"]
            
            # Load the full run
            council_run = feedback_store.load_run(run_id, db_path=self.db_path)
            if not council_run:
                continue
            
            # Get feedback for this run
            feedback_list = feedback_store.get_feedback_for_run(run_id, db_path=self.db_path)
            
            # Find the best choice
            best_agent = None
            for fb in feedback_list:
                if fb["is_best"] == 1:
                    best_agent = fb["item_name"]
                    break
            
            if not best_agent:
                continue
            
            # Get best agent's response
            best_response = None
            if best_agent == "Judge":
                best_response = council_run.judge_final
            else:
                for reply in council_run.agent_replies:
                    if reply.agent_name == best_agent:
                        best_response = reply.content
                        break
            
            if not best_response:
                continue
            
            # Create pairs with other agents
            for reply in council_run.agent_replies:
                if reply.agent_name != best_agent:
                    pairs.append({
                        "run_id": run_id,
                        "question": council_run.question,
                        "winner_text": best_response,
                        "loser_text": reply.content,
                        "winner_name": best_agent,
                        "loser_name": reply.agent_name
                    })
        
        if pairs:
            df = pd.DataFrame(pairs)
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False)
            return output_path, len(pairs)
        
        return None, 0
    
    def get_statistics(self) -> Dict:
        """Get statistics about stored feedback"""
        recent_runs = feedback_store.list_recent_runs(limit=1000, db_path=self.db_path)
        
        total_runs = len(recent_runs)
        runs_with_feedback = 0
        total_ratings = 0
        rating_sum = 0
        
        for run_summary in recent_runs:
            run_id = run_summary["run_id"]
            feedback_list = feedback_store.get_feedback_for_run(run_id, db_path=self.db_path)
            
            if feedback_list:
                runs_with_feedback += 1
                
                for fb in feedback_list:
                    if fb["rating"] is not None:
                        total_ratings += 1
                        rating_sum += fb["rating"]
        
        avg_rating = rating_sum / total_ratings if total_ratings > 0 else 0
        
        return {
            "total_runs": total_runs,
            "runs_with_feedback": runs_with_feedback,
            "total_ratings": total_ratings,
            "average_rating": round(avg_rating, 2)
        }
    
    def export_all_data(self, output_path: str = "data/council_export.json"):
        """Export all runs and feedback to JSON"""
        recent_runs = feedback_store.list_recent_runs(limit=1000, db_path=self.db_path)
        
        export_data = []
        
        for run_summary in recent_runs:
            run_id = run_summary["run_id"]
            council_run = feedback_store.load_run(run_id, db_path=self.db_path)
            feedback_list = feedback_store.get_feedback_for_run(run_id, db_path=self.db_path)
            
            if council_run:
                export_data.append({
                    "run": json.loads(council_run.model_dump_json()),
                    "feedback": feedback_list
                })
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(export_data, f, indent=2)
        
        return output_path, len(export_data)
