import os
import sys

# Ensure project root is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.main_pipeline import run_pipeline
from backend.reporting.pdf_report import generate_pdf_report

def test_pdf_generation():
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_reviews.csv')
    results = run_pipeline(data_path)
    
    pdf_bytes = generate_pdf_report(results)
    assert len(pdf_bytes) > 500, "PDF output seems empty or too small"
    assert os.path.exists("temp_report.pdf"), "temp_report.pdf was not written"
    print(f"[PASS] PDF Generation Successful! Size: {len(pdf_bytes)} bytes.")

if __name__ == "__main__":
    test_pdf_generation()
