#!/usr/bin/env python3
"""
Quick test to verify the ML service components work
"""
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from simple_adaptive import SimpleAdaptiveLearningSystem
    
    print("Testing SimpleAdaptiveLearningSystem...")
    
    # Create system
    system = SimpleAdaptiveLearningSystem()
    print("✅ System created successfully")
    
    # Test question generation
    question = system.generate_fraction_question("easy")
    print(f"✅ Generated question: {question['prompt']}")
    print(f"   Choices: {question['choices']}")
    print(f"   Answer: {question['answer']}")
    
    # Test performance tracking
    system.update_performance({
        "user_id": "test_user",
        "current_difficulty": "easy",
        "response_time_ms": 5000,
        "hints_used": 0,
        "correct": True,
        "last_scores": [1, 1, 0]
    })
    print("✅ Performance updated")
    
    # Test difficulty prediction
    next_diff = system.predict_next_difficulty({
        "user_id": "test_user",
        "current_difficulty": "easy",
        "response_time_ms": 5000,
        "hints_used": 0,
        "correct": True,
        "last_scores": [1, 1, 0]
    })
    print(f"✅ Next difficulty predicted: {next_diff}")
    
    print("\n🎉 All tests passed! The ML service should work.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
