import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.agent_service import process_candidate
from backend.config import settings

def test_model():
    print("Initializing OpenRouter Test...")
    print(f"Base URL: {settings.OPENAI_BASE_URL}")
    print(f"Model: {settings.OPENAI_MODEL_NAME}")
    
    if not settings.has_openai_key:
        print("ERROR: No API Key found in .env")
        return

    sample_cv = """
    Marta Developer
    Email: marta@example.com
    Experience:
    - 5 years of Python development.
    - Expert in FastAPI and PostgreSQL.
    - Built multi-agent AI systems using LangChain.
    - Docker and Kubernetes enthusiast.
    """
    
    sample_jd = """
    Senior Backend Engineer (AI)
    We are looking for a Python expert to build scalable AI services.
    Requirements:
    - Strong Python & FastAPI.
    - Experience with LLMs and Vector DBs.
    - Cloud and DevOps knowledge.
    """

    print("\nSending request to Minimax via OpenRouter (this may take a few seconds)...")
    
    try:
        result, mode = process_candidate(sample_cv, sample_jd)
        
        print("\nSUCCESS!")
        print(f"Mode: {mode}")
        print("-" * 30)
        print(f"Candidate: {result.candidate_name}")
        print(f"Score:     {result.score}/10")
        print(f"Confidence: {result.confidence_score}%")
        print(f"Risk Level: {result.risk_level}")
        print(f"Rec:        {result.recommendation}")
        print("-" * 30)
        print(f"Summary: {result.summary}")
        
    except Exception as e:
        print(f"\nFAILED: {str(e)}")

if __name__ == "__main__":
    test_model()
