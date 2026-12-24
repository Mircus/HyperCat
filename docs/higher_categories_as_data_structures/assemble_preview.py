"""Append the new self-contained chapter without modifying either input."""
from pathlib import Path
from pypdf import PdfReader, PdfWriter

base = Path(__file__).resolve().parent
writer = PdfWriter()
for name, label, length in [
    ("Higher_Categories_as_Data_Structures_v0.4.pdf", "First edition | v0.4", 61),
    ("Hyperdata.pdf", "Second edition draft | From graphs to hyperdata", 8),
]:
    reader = PdfReader(base / name)
    assert len(reader.pages) == length
    writer.append(reader, outline_item=label)
writer.add_metadata({"/Title": "Higher Categories as Data Structures | Hyperdata preview",
                     "/Author": "Mirco A. Mannucci"})
writer.write(base / "HyperCat_Book_Preview.pdf")
