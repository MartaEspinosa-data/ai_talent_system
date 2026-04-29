import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_text

jd_data = {
  "role": "Machine Learning Engineer",
  "seniority": "Senior",
  "required_skills": [
    "Python",
    "Machine Learning",
    "TensorFlow",
    "PyTorch",
    "Model Deployment",
    "APIs",
    "Docker",
    "Cloud Platforms"
  ],
  "preferred_skills": [
    "Kubernetes",
    "MLOps",
    "Feature Engineering",
    "Monitoring"
  ],
  "responsibilities": [
    "Train machine learning models",
    "Deploy models into production",
    "Monitor model performance",
    "Optimize inference pipelines",
    "Collaborate with data scientists"
  ],
  "soft_skills": [
    "Analytical thinking",
    "Collaboration",
    "Ownership"
  ]
}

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
    source_name="ML Engineer JD",
    doc_type="job_description",
    extra_metadata={"role": jd_data['role'], "seniority": jd_data['seniority']}
)

if result["status"] == "success":
    print(f"SUCCESS: Stored {result['chunks_stored']} chunks.")
else:
    print(f"FAILED: {result.get('error')}")
