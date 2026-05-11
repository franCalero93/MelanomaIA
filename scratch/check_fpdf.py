import fpdf
import os
print(f"fpdf path: {fpdf.__path__ if hasattr(fpdf, '__path__') else 'no path'}")
try:
    from fpdf import FPDF
    print("Import successful")
except ImportError as e:
    print(f"Import failed: {e}")
    import sys
    print(f"Python path: {sys.path}")
