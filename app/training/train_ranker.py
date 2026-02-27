"""
Train ranking models on debate feedback
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sentence_transformers import SentenceTransformer
import joblib
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app.feedback.dataset import DatasetGenerator


class ResponseRanker:
    """Train models to predict response quality ratings"""
    
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2", regressor_type: str = "ridge"):
        """
        Initialize the ranker
        
        Args:
            embedding_model: Name of sentence-transformers model
            regressor_type: "ridge" or "random_forest"
        """
        print(f"Loading embedding model: {embedding_model}...")
        self.embedding_model_name = embedding_model
        self.embedder = SentenceTransformer(embedding_model)
        self.regressor_type = regressor_type
        self.regressor = None
        self.metadata = {}
    
    def prepare_features(self, df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """
        Prepare features from response dataset
        
        Args:
            df: DataFrame with columns: question, response_text, rating
            
        Returns:
            X: Feature matrix (embeddings)
            y: Target ratings
        """
        print(f"Preparing features for {len(df)} samples...")
        
        # Concatenate question + response for embedding
        texts = []
        for _, row in df.iterrows():
            combined_text = f"Question: {row['question']}\n\nResponse: {row['response_text']}"
            texts.append(combined_text)
        
        # Generate embeddings
        print("Generating embeddings...")
        X = self.embedder.encode(texts, show_progress_bar=True)
        
        # Target ratings
        y = df["rating"].values
        
        print(f"Feature shape: {X.shape}, Target shape: {y.shape}")
        return X, y
    
    def train(self, dataset_path: str, test_size: float = 0.2, min_samples: int = 30):
        """
        Train the ranking model
        
        Args:
            dataset_path: Path to CSV dataset
            test_size: Fraction of data for testing
            min_samples: Minimum samples required for train/test split
        """
        print(f"\n{'='*60}")
        print("Training Response Quality Ranker")
        print(f"{'='*60}\n")
        
        # Load dataset
        print(f"Loading dataset from: {dataset_path}")
        df = pd.read_csv(dataset_path)
        
        # Filter out rows without ratings
        df = df[df["rating"].notna()]
        print(f"Found {len(df)} responses with ratings")
        
        if len(df) == 0:
            raise ValueError("No samples with ratings found in dataset")
        
        # Prepare features
        X, y = self.prepare_features(df)
        
        # Initialize regressor
        if self.regressor_type == "ridge":
            self.regressor = Ridge(alpha=1.0, random_state=42)
            print("Using Ridge Regression")
        else:
            self.regressor = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            print("Using Random Forest Regressor")
        
        # Train/test split or cross-validation
        if len(df) >= min_samples:
            print(f"\nSplitting data: {int(100*(1-test_size))}% train, {int(100*test_size)}% test")
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )
            
            # Train model
            print("Training model...")
            self.regressor.fit(X_train, y_train)
            
            # Evaluate
            train_score = self.regressor.score(X_train, y_train)
            test_score = self.regressor.score(X_test, y_test)
            
            train_pred = self.regressor.predict(X_train)
            test_pred = self.regressor.predict(X_test)
            
            from sklearn.metrics import mean_absolute_error
            train_mae = mean_absolute_error(y_train, train_pred)
            test_mae = mean_absolute_error(y_test, test_pred)
            
            metrics = {
                "train_r2": float(train_score),
                "test_r2": float(test_score),
                "train_mae": float(train_mae),
                "test_mae": float(test_mae),
                "train_samples": len(X_train),
                "test_samples": len(X_test)
            }
            
            print(f"\n{'='*60}")
            print("Training Results:")
            print(f"{'='*60}")
            print(f"Train R²:     {train_score:.4f}")
            print(f"Test R²:      {test_score:.4f}")
            print(f"Train MAE:    {train_mae:.4f}")
            print(f"Test MAE:     {test_mae:.4f}")
            print(f"Train samples: {len(X_train)}")
            print(f"Test samples:  {len(X_test)}")
            
        else:
            print(f"\nInsufficient samples ({len(df)} < {min_samples}). Using 5-fold CV.")
            
            # Use cross-validation
            cv_scores = cross_val_score(self.regressor, X, y, cv=min(5, len(df)), 
                                       scoring='r2', n_jobs=-1)
            
            # Train on all data
            print("Training on all data...")
            self.regressor.fit(X, y)
            
            all_pred = self.regressor.predict(X)
            from sklearn.metrics import mean_absolute_error
            all_mae = mean_absolute_error(y, all_pred)
            
            metrics = {
                "cv_r2_mean": float(cv_scores.mean()),
                "cv_r2_std": float(cv_scores.std()),
                "train_mae": float(all_mae),
                "total_samples": len(X)
            }
            
            print(f"\n{'='*60}")
            print("Training Results (Cross-Validation):")
            print(f"{'='*60}")
            print(f"CV R² (mean): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
            print(f"Train MAE:    {all_mae:.4f}")
            print(f"Total samples: {len(X)}")
        
        # Store metadata
        self.metadata = {
            "embedder_model": self.embedding_model_name,
            "regressor_type": self.regressor_type,
            "num_samples": len(df),
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics
        }
        
        return metrics
    
    def predict(self, question: str, response_text: str) -> float:
        """
        Predict quality rating for a response
        
        Args:
            question: The question
            response_text: The response text
            
        Returns:
            Predicted rating (1-5)
        """
        if self.regressor is None:
            raise ValueError("Model not trained yet")
        
        combined_text = f"Question: {question}\n\nResponse: {response_text}"
        embedding = self.embedder.encode([combined_text])
        prediction = self.regressor.predict(embedding)[0]
        
        # Clip to valid range
        return float(np.clip(prediction, 1.0, 5.0))
    
    def save(self, model_path: str = "models/ranker.joblib"):
        """Save trained model and metadata"""
        if self.regressor is None:
            raise ValueError("No model to save")
        
        Path(model_path).parent.mkdir(parents=True, exist_ok=True)
        
        model_artifact = {
            "embedder_model": self.embedding_model_name,
            "regressor": self.regressor,
            "regressor_type": self.regressor_type,
            "metadata": self.metadata
        }
        
        joblib.dump(model_artifact, model_path)
        print(f"\n✅ Model saved to: {model_path}")
    
    @classmethod
    def load(cls, model_path: str = "models/ranker.joblib") -> "ResponseRanker":
        """Load trained model"""
        artifact = joblib.load(model_path)
        
        ranker = cls(
            embedding_model=artifact["embedder_model"],
            regressor_type=artifact.get("regressor_type", "ridge")
        )
        ranker.regressor = artifact["regressor"]
        ranker.metadata = artifact.get("metadata", {})
        
        return ranker


def main():
    """CLI interface for training"""
    print("\n" + "="*60)
    print("Council of AI - Response Quality Ranker Training")
    print("="*60 + "\n")
    
    # Generate dataset from feedback
    print("Step 1: Generating dataset from feedback...")
    dataset_gen = DatasetGenerator()
    dataset_path, num_samples = dataset_gen.generate_response_dataset()
    
    if num_samples == 0:
        print("\n❌ No feedback data available for training.")
        print("Please run some council debates and save feedback first.")
        return
    
    print(f"✅ Generated dataset with {num_samples} samples")
    print(f"   Saved to: {dataset_path}\n")
    
    # Train model
    print("Step 2: Training model...")
    ranker = ResponseRanker(
        embedding_model="all-MiniLM-L6-v2",
        regressor_type="ridge"  # Can change to "random_forest"
    )
    
    try:
        metrics = ranker.train(dataset_path)
        
        # Save model
        print("\nStep 3: Saving model...")
        model_path = "models/ranker.joblib"
        ranker.save(model_path)
        
        print(f"\n{'='*60}")
        print("Training Complete!")
        print(f"{'='*60}")
        print(f"Model saved to: {model_path}")
        print(f"Samples used: {ranker.metadata['num_samples']}")
        print(f"Timestamp: {ranker.metadata['timestamp']}")
        
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
