import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_file

resume_path = "scripts/data-engineer_resume.pdf"

print(f"Ingesting resume from {resume_path}...")

result = ingest_file(
    file_path=resume_path,
    doc_type="resume",
    extra_metadata={"role": "Data Engineer", "candidate_name": "First Last"}
)

if result["status"] == "success":
    print(f"SUCCESS: Stored {result['chunks_stored']} chunks.")
    print(f"Source: {result['source']}")
else:
    print(f"FAILED: {result.get('error')}")
