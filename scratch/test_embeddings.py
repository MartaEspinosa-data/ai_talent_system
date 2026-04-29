import sys
from pathlib import Path
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.config import settings
from langchain_openai import OpenAIEmbeddings

logging.basicConfig(level=logging.INFO)

print(f"Base URL: {settings.OPENAI_BASE_URL}")
print(f"Key: {settings.OPENAI_API_KEY[:10]}...")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=settings.OPENAI_API_KEY,
    openai_api_base=settings.OPENAI_BASE_URL,
)

test_text = "This is a test document to check embeddings."
try:
    vector = embeddings.embed_query(test_text)
    print(f"SUCCESS: Vector length: {len(vector)}")
except Exception as e:
    print(f"FAILED: {e}")
