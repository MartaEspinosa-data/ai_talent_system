import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import _clean_source_name

test_cases = [
    ("Who The A Method for Hiring_ (z-library.sk, 1lib.sk, z-lib.sk)-1.epub", "Who The A Method for Hiring"),
    ("Clean Title.pdf", "Clean Title"),
    ("Book Name (z-lib.org).docx", "Book Name"),
    ("Another Book (1lib.sk)-2.epub", "Another Book"),
    ("Simple_Book_Name.txt", "Simple_Book_Name"),
    ("Document (zlibrary).pdf", "Document"),
]

print("Testing _clean_source_name:")
for input_name, expected in test_cases:
    result = _clean_source_name(input_name)
    status = "PASS" if result == expected else "FAIL"
    print(f"[{status}] Input: {input_name}")
    print(f"   Result:   {result}")
    print(f"   Expected: {expected}")
    print("-" * 20)
