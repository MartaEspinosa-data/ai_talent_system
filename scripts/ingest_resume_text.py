import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_text

resume_text = """
CANDIDATE: FIRST LAST
ROLE: Data Engineer
LOCATION: Bay Area, California
CONTACT: professionalemail@resumeworded.com | +1-234-456-789 | linkedin.com/in/username

SUMMARY:
Data Engineer with five years of experience deploying and maintaining network infrastructures. 
Strong track record of accurately conducting system improvement and enhancing sales growth.

PROFESSIONAL EXPERIENCE:

Resume Worded, New York, NY | 2020 – Present
Data Engineer
- Conducted security assessments and made recommendations for disaster recovery, network appliances, remote access, servers, and directory services security.
- Identified means to reduce and control expenses by conducting cost, schedule, and contract performance analysis, and improving resource allocation by 20%.
- Designed the data pipeline architecture for a new product that quickly scaled from 0 to 100,000 daily active users.
- Led a team of two full-time employees and two contractors.
- Ingested data from data sources using a combination of SQL, Google Analytics API, and Salesforce API using Python to create data views to be used in BI tools.

Growthsi, San Diego, CA | 2016 – 2020
Big Data Analyst
- Collected, cleansed, and provided modeling and analyses of structured and unstructured data used for business initiatives which resulted in $1M annual savings.
- Created impactful dashboards in Excel and Tableau for data reporting. Extracted, interpreted, and analyzed data to identify key metrics and transform data into meaningful, actionable information.
- Designed and built statistical analysis models on large data sets that helped increase online sales up to 10% per product.

Rofocus, New York, NY | 2012 – 2016
Junior Data Analyst
- Assisted data scientists with analysis that increased sales performance by 20%.
- Spearheaded in-depth analysis of stockroom analysis of stockroom operations that lead to a 15% decrease in operating costs.
- Worked closely with operations to identify customer needs and demands.

EDUCATION:

Resume Worded University, San Francisco, CA | 2012
Bachelor of Electrical Engineering
- Awards: Resume Worded Teaching Fellow (only 5 awarded to class), Dean’s List 2012 (Top 10%)
- Completed one-year study abroad with Singapore University

SKILLS & OTHER:
- Skills: Python, Google Analytics, Networking protocol, IP address structure, Tableau, Routing protocol, Network security systems, Salesforce
- Volunteering: Volunteer 20 hours/month at the ABC foundation, leading pro-bono city projects
"""

print(f"Ingesting Data Engineer resume for First Last...")

result = ingest_text(
    text=resume_text,
    source_name="Data Engineer Resume - First Last",
    doc_type="resume",
    extra_metadata={"candidate_name": "First Last", "role": "Data Engineer"}
)

if result["status"] == "success":
    print(f"SUCCESS: Stored {result['chunks_stored']} chunks.")
else:
    print(f"FAILED: {result.get('error')}")
