"""
Evaluation metrics for response quality models
"""
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from typing import Dict, List
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app.training.train_ranker import ResponseRanker
from app.feedback.dataset import DatasetGenerator


class RankerEvaluator:
    """Evaluate response quality ranking models"""
    
    def __init__(self, model_path: str = "models/ranker.joblib"):
        """
        Initialize evaluator with trained model
        
        Args:
            model_path: Path to saved model
        """
        print(f"Loading model from: {model_path}")
        self.ranker = ResponseRanker.load(model_path)
        print(f"✅ Model loaded successfully")
        print(f"   Trained: {self.ranker.metadata.get('timestamp', 'Unknown')}")
        print(f"   Samples: {self.ranker.metadata.get('num_samples', 'Unknown')}\n")
    
    def evaluate_rating_prediction(self, dataset_path: str) -> Dict:
        """
        Evaluate rating prediction accuracy
        
        Args:
            dataset_path: Path to CSV dataset
            
        Returns:
            Dictionary of metrics
        """
        print("Evaluating rating prediction...")
        
        # Load dataset
        df = pd.read_csv(dataset_path)
        df = df[df["rating"].notna()]
        
        if len(df) == 0:
            raise ValueError("No samples with ratings in dataset")
        
        # Generate predictions
        y_true = []
        y_pred = []
        
        print(f"Generating predictions for {len(df)} samples...")
        for _, row in df.iterrows():
            y_true.append(row["rating"])
            pred = self.ranker.predict(row["question"], row["response_text"])
            y_pred.append(pred)
        
        y_true = np.array(y_true)
        y_pred = np.array(y_pred)
        
        # Calculate metrics
        mae = mean_absolute_error(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_true, y_pred)
        
        metrics = {
            "mae": float(mae),
            "mse": float(mse),
            "rmse": float(rmse),
            "r2": float(r2),
            "num_samples": len(df)
        }
        
        print(f"✅ Rating Prediction Metrics:")
        print(f"   MAE:  {mae:.4f}")
        print(f"   RMSE: {rmse:.4f}")
        print(f"   R²:   {r2:.4f}\n")
        
        return metrics
    
    def evaluate_ranking_accuracy(self, dataset_path: str) -> Dict:
        """
        Evaluate ranking accuracy using top-1 accuracy
        For each question, rank responses by predicted score and check if
        the best_choice is ranked first
        
        Args:
            dataset_path: Path to CSV dataset
            
        Returns:
            Dictionary of ranking metrics
        """
        print("Evaluating ranking accuracy...")
        
        # Load dataset
        df = pd.read_csv(dataset_path)
        
        # Group by question (run_id serves as question identifier)
        grouped = df.groupby('question')
        
        top1_correct = 0
        total_questions = 0
        
        for question, group in grouped:
            # Only evaluate if we have is_best information
            if group["is_best"].sum() == 0:
                continue
            
            # Generate predictions for all responses to this question
            predictions = []
            for _, row in group.iterrows():
                pred = self.ranker.predict(row["question"], row["response_text"])
                predictions.append({
                    "agent_name": row["agent_name"],
                    "predicted_score": pred,
                    "is_best": row["is_best"]
                })
            
            # Rank by predicted score
            predictions.sort(key=lambda x: x["predicted_score"], reverse=True)
            
            # Check if top-1 is the actual best
            if predictions[0]["is_best"] == 1:
                top1_correct += 1
            
            total_questions += 1
        
        if total_questions == 0:
            print("⚠️  No questions with best_choice available for ranking evaluation")
            return {
                "top1_accuracy": 0.0,
                "total_questions": 0
            }
        
        top1_accuracy = top1_correct / total_questions
        
        metrics = {
            "top1_accuracy": float(top1_accuracy),
            "top1_correct": int(top1_correct),
            "total_questions": int(total_questions)
        }
        
        print(f"✅ Ranking Accuracy Metrics:")
        print(f"   Top-1 Accuracy: {top1_accuracy:.2%} ({top1_correct}/{total_questions})\n")
        
        return metrics
    
    def generate_full_report(self, dataset_path: str) -> Dict:
        """
        Generate complete evaluation report
        
        Args:
            dataset_path: Path to CSV dataset
            
        Returns:
            Dictionary with all metrics
        """
        print(f"\n{'='*60}")
        print("Full Evaluation Report")
        print(f"{'='*60}\n")
        
        rating_metrics = self.evaluate_rating_prediction(dataset_path)
        ranking_metrics = self.evaluate_ranking_accuracy(dataset_path)
        
        full_report = {
            "model_metadata": self.ranker.metadata,
            "rating_prediction": rating_metrics,
            "ranking_accuracy": ranking_metrics
        }
        
        return full_report
    
    def save_report(self, report: Dict, output_path: str = "reports/evaluation.json"):
        """Save evaluation report to JSON"""
        import json
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Report saved to: {output_path}")


def main():
    """CLI interface for evaluation"""
    print("\n" + "="*60)
    print("Council of AI - Model Evaluation")
    print("="*60 + "\n")
    
    # Check if model exists
    model_path = "models/ranker.joblib"
    if not Path(model_path).exists():
        print(f"❌ No trained model found at: {model_path}")
        print("Please run training first: python -m app.training.train_ranker")
        return
    
    # Generate dataset
    print("Step 1: Generating evaluation dataset...")
    dataset_gen = DatasetGenerator()
    dataset_path, num_samples = dataset_gen.generate_response_dataset()
    
    if num_samples == 0:
        print("\n❌ No feedback data available for evaluation.")
        return
    
    print(f"✅ Generated dataset with {num_samples} samples\n")
    
    # Initialize evaluator
    print("Step 2: Loading model and evaluating...")
    evaluator = RankerEvaluator(model_path)
    
    try:
        # Generate full report
        report = evaluator.generate_full_report(dataset_path)
        
        # Save report
        report_path = "reports/evaluation.json"
        evaluator.save_report(report, report_path)
        
        print(f"\n{'='*60}")
        print("Evaluation Complete!")
        print(f"{'='*60}")
        print(f"Report saved to: {report_path}")
        
    except Exception as e:
        print(f"\n❌ Evaluation failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
