import google.generativeai as genai
from sklearn.ensemble import RandomForestClassifier
import numpy as np
import json
import os
import time
from typing import Dict, List

# Initialize Gemini API
api_key = os.getenv('GEMINI_API_KEY', 'AIzaSyCvbUiBJDCbTQprdydxmBbRQE8pwjFE8DY')
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')

class AdaptiveLearningSystem:
    def __init__(self):
        # Initialize with a basic model. It will be refitted as data comes in.
        self.model = RandomForestClassifier(random_state=42) 
        self.difficulty_levels = {
            "very_easy": 1,
            "easy": 2,
            "medium": 3,
            "hard": 4,
            "very_hard": 5
        }
        # Features: [current_difficulty, avg_response_time, hints_used, avg_last_n_scores]
        self.X_train = []  
        self.y_train = []  # Labels: 1 for correct, 0 for incorrect

        # Initial dummy data to allow early predictions without errors
        # This will be quickly replaced by real user data.
        self._add_dummy_training_data()

    def _add_dummy_training_data(self):
        # Add some initial data to allow the model to be fitted right away
        # This prevents errors if predict_next_difficulty is called before update_model
        # Example: user answered medium question correctly, quickly, no hints, good scores
        self.X_train.append([self.difficulty_levels["medium"], 5.0, 0, 1.0])
        self.y_train.append(1)
        # Example: user answered hard question incorrectly, slowly, used hint, poor scores
        self.X_train.append([self.difficulty_levels["hard"], 20.0, 1, 0.5])
        self.y_train.append(0)
        self.model.fit(np.array(self.X_train), np.array(self.y_train))


    def generate_fraction_question(self, difficulty_level: str) -> dict:
        prompt = f"""Generate a {difficulty_level} difficulty math fraction question for grade 5-8 students.
        
        Difficulty guidelines:
        - easy: Basic addition/subtraction with same denominators (e.g., 1/4 + 2/4)
        - medium: Different denominators, simple LCM (e.g., 1/3 + 1/6)
        - hard: Complex fractions, mixed numbers, or comparison (e.g., 2/3 + 1/4, which is larger: 3/5 or 2/3)
        
        Return ONLY valid JSON with these exact fields:
        {{
            "question": "The fraction problem as a clear question",
            "choices": ["option1", "option2", "option3", "option4"],
            "correct_answer": "the correct answer",
            "hint": "A helpful hint for students"
        }}
        
        Make sure the correct_answer matches one of the choices exactly."""

        response = model.generate_content(prompt)
        try:
            question_data = json.loads(response.text)
            return {
                "id": f"ai_q_{int(time.time() * 1000)}",  # Generate unique ID
                "type": "mcq",
                "prompt": question_data["question"],
                "choices": question_data["choices"],
                "answer": question_data["correct_answer"],
                "difficulty": difficulty_level,
                "hint": question_data["hint"]
            }
        except json.JSONDecodeError:
            print(f"Error decoding JSON from Gemini: {response.text}")
            # Fallback question if API fails
            return {
                "id": f"fallback_q_{int(time.time() * 1000)}",
                "type": "mcq",
                "prompt": "What is 1/2 + 1/4?",
                "choices": ["3/4", "2/6", "1/6", "5/4"],
                "answer": "3/4",
                "difficulty": "medium",
                "hint": "Convert fractions to same denominator"
            }
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return {
                "id": f"fallback_q_{int(time.time() * 1000)}",
                "type": "mcq",
                "prompt": "What is 1/2 + 1/4?",
                "choices": ["3/4", "2/6", "1/6", "5/4"],
                "answer": "3/4",
                "difficulty": "medium",
                "hint": "Convert fractions to same denominator"
            }


    def update_model(self, user_data: Dict):
        """Update the ML model with new user performance data"""
        if not user_data["last_scores"]: # Handle case where last_scores might be empty
            avg_last_score = 0
        else:
            avg_last_score = sum(user_data["last_scores"]) / len(user_data["last_scores"])

        features = [
            self.difficulty_levels[user_data["current_difficulty"]],
            user_data["response_time_ms"] / 1000,  # convert to seconds
            user_data["hints_used"],
            avg_last_score
        ]
        
        self.X_train.append(features)
        self.y_train.append(1 if user_data["correct"] else 0)
        
        # Always refit the model with new data
        self.model.fit(np.array(self.X_train), np.array(self.y_train))

    def predict_next_difficulty(self, user_data: Dict) -> str:
        """Predict appropriate difficulty for next question"""
        # Ensure the model is fitted before making predictions
        if not hasattr(self.model, 'classes_'):
            # This should ideally not happen with dummy data, but as a safeguard
            self._add_dummy_training_data() 
            print("Warning: Model not fitted, using dummy data for initial fit.")

        if not user_data["last_scores"]:
            avg_last_score = 0
        else:
            avg_last_score = sum(user_data["last_scores"]) / len(user_data["last_scores"])

        # Create features for prediction, ensuring current_difficulty is based on the input user_data
        current_difficulty_val = self.difficulty_levels.get(user_data["current_difficulty"], self.difficulty_levels["medium"])

        features = np.array([[
            current_difficulty_val,
            user_data["response_time_ms"] / 1000,
            user_data["hints_used"],
            avg_last_score
        ]])
        
        # Predict success probability at each difficulty level
        best_difficulty = "medium"  # default
        best_prob_diff = float('inf') # Initialize with a large value
        target_prob = 0.7  # We want questions where student has ~70% chance of success
        
        for diff_name, diff_level_val in self.difficulty_levels.items():
            # Temporarily modify the difficulty feature for this prediction
            test_features = np.copy(features)
            test_features[0][0] = diff_level_val
            
            # Get the probability of the positive class (1, meaning correct)
            # Ensure the class 1 probability is what we're looking for
            if 1 in self.model.classes_:
                prob_index = list(self.model.classes_).index(1)
                prob = self.model.predict_proba(test_features)[0][prob_index]
            else:
                prob = 0.5 # Default if model hasn't seen positive class yet (unlikely with dummy data)

            # Find the difficulty level whose predicted success probability is closest to target_prob
            if abs(prob - target_prob) < best_prob_diff:
                best_prob_diff = abs(prob - target_prob)
                best_difficulty = diff_name
                
        return best_difficulty