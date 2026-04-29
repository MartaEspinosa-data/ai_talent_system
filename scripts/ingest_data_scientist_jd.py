import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_text

jd_data = {
  "role": "Data Scientist",
  "seniority": "Senior",
  "required_skills": [
    "Python",
    "Statistics",
    "Machine Learning",
    "SQL",
    "Data Visualization",
    "Experimentation"
  ],
  "preferred_skills": [
    "NLP",
    "Deep Learning",
    "A/B Testing",
    "Business Intelligence"
  ],
  "responsibilities": [
    "Analyze business data",
    "Build predictive models",
    "Design experiments",
    "Communicate insights",
    "Support business decisions"
  ],
  "soft_skills": [
    "Communication",
    "Critical thinking",
    "Business understanding"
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
    source_name="Data Scientist JD",
    doc_type="job_description",
    extra_metadata={"role": jd_data['role'], "seniority": jd_data['seniority']}
)

if result["status"] == "success":
    print(f"SUCCESS: Stored {result['chunks_stored']} chunks.")
else:
    print(f"FAILED: {result.get('error')}")
