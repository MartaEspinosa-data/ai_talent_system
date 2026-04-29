import sys
import json
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_text

jd_data = {
  "role": "AI Engineer",
  "seniority": "Mid-Senior",
  "required_skills": [
    "Python",
    "Machine Learning",
    "LLM integration",
    "Prompt Engineering",
    "API Development",
    "Vector Databases",
    "Docker",
    "Cloud Platforms"
  ],
  "preferred_skills": [
    "LangChain",
    "FastAPI",
    "MLOps",
    "Kubernetes"
  ],
  "responsibilities": [
    "Design and deploy AI-powered applications",
    "Integrate large language models into business workflows",
    "Build retrieval augmented generation systems",
    "Optimize inference performance",
    "Collaborate with product and engineering teams"
  ],
  "soft_skills": [
    "Problem solving",
    "Communication",
    "Ownership"
  ]
}

# Convert to a readable text block for better RAG retrieval
resp_list = "\n- ".join(jd_data['responsibilities'])
text_content = f"""
ROLE: {jd_data['role']}
SENIORITY: {jd_data['seniority']}

REQUIRED SKILLS:
{', '.join(jd_data['required_skills'])}

PREFERRED SKILLS:
{', '.join(jd_data['preferred_skills'])}

RESPONSIBILITIES:
- {resp_list}

SOFT SKILLS:
{', '.join(jd_data['soft_skills'])}
"""

print(f"Ingesting JD for {jd_data['role']}...")

result = ingest_text(
    text=text_content,
    source_name="AI Engineer JD",
    doc_type="job_description",
    extra_metadata={"role": jd_data['role'], "seniority": jd_data['seniority']}
)

if result["status"] == "success":
    print(f"SUCCESS: Stored {result['chunks_stored']} chunks.")
else:
    print(f"FAILED: {result.get('error')}")
