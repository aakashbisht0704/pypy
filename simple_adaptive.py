import google.generativeai as genai
import json
import os
import time
from typing import Dict, List

# Initialize Gemini API
api_key = os.getenv('GEMINI_API_KEY', 'AIzaSyCvbUiBJDCbTQprdydxmBbRQE8pwjFE8DY')
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')

class SimpleAdaptiveLearningSystem:
    def __init__(self):
        self.difficulty_levels = {
            "very_easy": 1,
            "easy": 2,
            "medium": 3,
            "hard": 4,
            "very_hard": 5
        }
        # Track user performance for simple adaptive logic
        self.user_performance = {}
        # Track generated questions to avoid repetition
        self.question_history = set()

    def generate_fraction_question(self, difficulty_level: str) -> dict:
        # Add randomization to ensure different questions
        import random
        random_seed = random.randint(1, 1000)
        
        # Add more variety with different question types
        question_types = [
            "addition with same denominators",
            "subtraction with same denominators", 
            "addition with different denominators",
            "subtraction with different denominators",
            "comparing fractions",
            "word problems with fractions",
            "mixed number operations"
        ]
        
        selected_type = random.choice(question_types)
        
        prompt = f"""Generate a {difficulty_level} difficulty math fraction question for grade 5-8 students.
        
        CRITICAL: Create a COMPLETELY UNIQUE question. Use these specific requirements:
        - Question type: {selected_type}
        - Random seed: {random_seed}
        - Use different numbers than: 1/4, 2/4, 3/4, 1/3, 1/6, 2/3, 1/2
        - Vary the context (pizza, cake, money, time, etc.)
        - Use different fraction values (try 1/5, 2/7, 3/8, 4/9, etc.)
        
        Difficulty guidelines:
        - easy: Basic operations with same denominators (e.g., 2/7 + 3/7, 5/8 - 2/8)
        - medium: Different denominators, simple LCM (e.g., 1/5 + 2/10, 3/4 - 1/8)
        - hard: Complex fractions, mixed numbers, or comparison (e.g., 2/7 + 3/8, which is larger: 4/9 or 3/7)
        
        Be creative with numbers and contexts. NO REPEATS!
        
        Return ONLY valid JSON with these exact fields:
        {{
            "question": "The fraction problem as a clear question",
            "choices": ["option1", "option2", "option3", "option4"],
            "correct_answer": "the correct answer",
            "hint": "A helpful hint for students"
        }}
        
        Make sure the correct_answer matches one of the choices exactly."""

        try:
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]  # Remove ```json
            if response_text.startswith('```'):
                response_text = response_text[3:]   # Remove ```
            if response_text.endswith('```'):
                response_text = response_text[:-3]  # Remove trailing ```
            
            response_text = response_text.strip()
            question_data = json.loads(response_text)
            
            # Create a unique identifier for this question
            question_id = f"ai_q_{int(time.time() * 1000)}"
            question_prompt = question_data["question"]
            
            # Check if we've seen this question before (simple check)
            if question_prompt in self.question_history:
                print(f"Duplicate question detected, generating fallback: {question_prompt}")
                return self._get_fallback_question(difficulty_level)
            
            # Add to history
            self.question_history.add(question_prompt)
            
            return {
                "id": question_id,
                "type": "mcq",
                "prompt": question_prompt,
                "choices": question_data["choices"],
                "answer": question_data["correct_answer"],
                "difficulty": difficulty_level,
                "hint": question_data["hint"]
            }
        except json.JSONDecodeError:
            print(f"Error decoding JSON from Gemini: {response.text}")
            return self._get_fallback_question(difficulty_level)
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return self._get_fallback_question(difficulty_level)

    def _get_fallback_question(self, difficulty_level: str) -> dict:
        """Generate fallback questions based on difficulty with variety"""
        import random
        
        fallback_questions = {
            "easy": [
                {
                    "prompt": "What is 1/4 + 2/4?",
                    "choices": ["3/4", "3/8", "1/2", "2/4"],
                    "answer": "3/4",
                    "hint": "Add the numerators when denominators are the same"
                },
                {
                    "prompt": "What is 3/5 - 1/5?",
                    "choices": ["2/5", "4/5", "2/10", "1/5"],
                    "answer": "2/5",
                    "hint": "Subtract the numerators when denominators are the same"
                },
                {
                    "prompt": "What is 2/6 + 1/6?",
                    "choices": ["3/6", "1/2", "3/12", "1/3"],
                    "answer": "3/6",
                    "hint": "Add the numerators: 2 + 1 = 3"
                }
            ],
            "medium": [
                {
                    "prompt": "What is 1/3 + 1/6?",
                    "choices": ["1/2", "2/9", "1/9", "2/6"],
                    "answer": "1/2",
                    "hint": "Find the LCM of 3 and 6, which is 6"
                },
                {
                    "prompt": "What is 2/5 + 1/10?",
                    "choices": ["1/2", "3/10", "5/10", "3/15"],
                    "answer": "1/2",
                    "hint": "Convert 2/5 to 4/10, then add 1/10"
                },
                {
                    "prompt": "What is 3/4 - 1/8?",
                    "choices": ["5/8", "2/4", "1/2", "4/8"],
                    "answer": "5/8",
                    "hint": "Convert 3/4 to 6/8, then subtract 1/8"
                }
            ],
            "hard": [
                {
                    "prompt": "What is 2/3 + 1/4?",
                    "choices": ["11/12", "3/7", "3/12", "2/7"],
                    "answer": "11/12",
                    "hint": "LCM of 3 and 4 is 12. Convert: 8/12 + 3/12"
                },
                {
                    "prompt": "Which is larger: 3/5 or 2/3?",
                    "choices": ["3/5", "2/3", "They are equal", "Cannot determine"],
                    "answer": "2/3",
                    "hint": "Cross multiply: 3×3=9 vs 5×2=10, so 2/3 is larger"
                },
                {
                    "prompt": "What is 1/2 + 1/3 + 1/6?",
                    "choices": ["1", "6/11", "3/11", "11/6"],
                    "answer": "1",
                    "hint": "LCM is 6: 3/6 + 2/6 + 1/6 = 6/6 = 1"
                }
            ]
        }
        
        questions = fallback_questions.get(difficulty_level, fallback_questions["medium"])
        question = random.choice(questions)
        
        return {
            "id": f"fallback_q_{int(time.time() * 1000)}",
            "type": "mcq",
            "prompt": question["prompt"],
            "choices": question["choices"],
            "answer": question["answer"],
            "difficulty": difficulty_level,
            "hint": question["hint"]
        }

    def update_performance(self, user_data: Dict):
        """Track user performance for adaptive difficulty"""
        user_id = user_data["user_id"]
        if user_id not in self.user_performance:
            self.user_performance[user_id] = {
                "correct_count": 0,
                "total_count": 0,
                "recent_scores": [],
                "current_difficulty": "easy"
            }
        
        perf = self.user_performance[user_id]
        perf["total_count"] += 1
        if user_data["correct"]:
            perf["correct_count"] += 1
        
        # Keep last 5 scores
        perf["recent_scores"].append(1 if user_data["correct"] else 0)
        if len(perf["recent_scores"]) > 5:
            perf["recent_scores"].pop(0)

    def predict_next_difficulty(self, user_data: Dict) -> str:
        """Simple adaptive difficulty based on recent performance"""
        user_id = user_data["user_id"]
        
        if user_id not in self.user_performance:
            return "easy"
        
        perf = self.user_performance[user_id]
        recent_scores = perf["recent_scores"]
        
        if not recent_scores:
            return "easy"
        
        # Calculate recent accuracy
        recent_accuracy = sum(recent_scores) / len(recent_scores)
        
        # Simple adaptive logic
        if recent_accuracy >= 0.8:  # 80% or higher accuracy
            if perf["current_difficulty"] == "easy":
                perf["current_difficulty"] = "medium"
            elif perf["current_difficulty"] == "medium":
                perf["current_difficulty"] = "hard"
        elif recent_accuracy <= 0.4:  # 40% or lower accuracy
            if perf["current_difficulty"] == "hard":
                perf["current_difficulty"] = "medium"
            elif perf["current_difficulty"] == "medium":
                perf["current_difficulty"] = "easy"
        
        return perf["current_difficulty"]
