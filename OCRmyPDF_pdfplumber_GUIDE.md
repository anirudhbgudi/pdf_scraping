# OCRmyPDF → pdfplumber: Scanned PDF Table Extraction Guide

A step-by-step tutorial to extract tables from scanned PDFs using OCRmyPDF for OCR and pdfplumber for table extraction.

---

## Table of Contents

1. [Overview](#overview)
2. [System Dependencies](#system-dependencies)
3. [Python Environment & Packages](#python-environment--packages)
4. [OCRmyPDF: Turn Scanned PDFs into Searchable PDFs](#ocrmypdf-turn-scanned-pdfs-into-searchable-pdfs)
5. [pdfplumber: Extract Tables from OCRed PDFs](#pdfplumber-extract-tables-from-ocred-pdfs)
6. [Tuning Table Detection](#tuning-table-detection)
7. [Visual Debugging](#visual-debugging)
8. [Common Troubleshooting](#common-troubleshooting)
9. [Complete Example Script](#complete-example-script)

---

## Overview

**Pipeline:**
- Scanned PDF (image-based) → **OCRmyPDF** (adds OCR layer) → Searchable PDF → **pdfplumber** (finds & extracts tables) → CSV

**Why this approach?**
- OCRmyPDF leverages Tesseract (robust, open-source OCR) to add searchable text to image PDFs.
- pdfplumber then uses the now-visible text layout + optional line detection to locate and extract table structures.
- Result: clean CSV outputs with minimal manual intervention.

---

## System Dependencies

### macOS (Homebrew)

Install Tesseract (OCR engine) and Ghostscript (PDF manipulation):

```bash
brew install tesseract
brew install ghostscript
```

Verify installation:
```bash
which tesseract
tesseract --version
```

Expected output: Tesseract version number (e.g., `tesseract 5.x.x`).

### Install Xcode Command-Line Tools (if not already installed)

```bash
xcode-select --install
```

---

## Python Environment & Packages

### 1. Create & Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Update `requirements.txt`

Add these lines to your `requirements.txt`:

```
ocrmypdf>=1.29.0
pdfplumber>=0.10.0
pandas>=2.0.0
pillow>=10.0.0
```

### 3. Install Packages

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

If `pikepdf` (a dependency of `ocrmypdf`) fails to install, install qpdf headers first:

```bash
brew install qpdf pkg-config
pip install --no-binary :all: pikepdf
pip install -r requirements.txt
```

---

## OCRmyPDF: Turn Scanned PDFs into Searchable PDFs

### What OCRmyPDF Does

- Reads a PDF (scanned or mixed).
- Uses Tesseract to recognize text in images.
- Adds an invisible text layer **behind** the images (preserves original layout).
- Outputs a new PDF where text is searchable and selectable.

### Basic Usage: Command Line

```bash
ocrmypdf --deskew --rotate-pages data/sample-invoice.pdf data/sample-invoice.ocr.pdf
```

**Flags explained:**
- `--deskew`: Correct minor page tilts (optional but recommended).
- `--rotate-pages`: Auto-detect and fix page rotations.
- `--language eng`: Specify language(s) for Tesseract (default: `eng`; use `eng+spa` for multiple).
- `--force-ocr`: Force OCR even if PDF already has text.

**Output:** `data/sample-invoice.ocr.pdf` (new file with OCR layer added).

### Python API Usage

If you prefer to call OCRmyPDF from Python:

```python
import ocrmypdf

input_pdf = "data/sample-invoice.pdf"
output_pdf = "data/sample-invoice.ocr.pdf"

ocrmypdf.ocr(
    input_pdf, 
    output_pdf, 
    deskew=True, 
    rotate_pages=True,
    language="eng"
)

print(f"OCRed PDF saved to: {output_pdf}")
```

---

## pdfplumber: Extract Tables from OCRed PDFs

### What pdfplumber Does

- Opens a PDF and provides tools to find tables.
- Uses **text layout** and optional **line detection** to identify table boundaries.
- Extracts table contents as a 2D list (rows and columns).
- No external dependencies beyond Python (uses PIL internally).

### Minimal Example: Extract All Tables to CSV

```python
import pdfplumber
import csv

input_pdf = "data/sample-invoice.ocr.pdf"

with pdfplumber.open(input_pdf) as pdf:
    for page_num, page in enumerate(pdf.pages, start=1):
        tables = page.extract_tables()
        
        for t_idx, table in enumerate(tables, start=1):
            # table is a list of rows; each row is a list of cell values
            out_path = f"out_table_page{page_num}_{t_idx}.csv"
            
            with open(out_path, "w", newline="") as f:
                writer = csv.writer(f)
                for row in table:
                    # Replace None (empty cells) with empty strings for cleaner CSV
                    writer.writerow([cell if cell is not None else "" for cell in row])
            
            print(f"✓ Saved: {out_path}")
```

**What happens:**
1. Loop through each page.
2. Call `page.extract_tables()` to get all tables on that page.
3. For each table, write rows to a CSV file.

### Using pandas (Slightly More Robust)

If you want to treat the first row as a column header (optional):

```python
import pdfplumber
import pandas as pd

input_pdf = "data/sample-invoice.ocr.pdf"

with pdfplumber.open(input_pdf) as pdf:
    for pno, page in enumerate(pdf.pages, 1):
        tables = page.extract_tables()
        
        for ti, tab in enumerate(tables, 1):
            if not tab:
                continue  # Skip empty tables
            
            # Convert list of rows to DataFrame
            df = pd.DataFrame(tab[1:], columns=tab[0])  # First row as headers
            
            out_path = f"table_p{pno}_{ti}.csv"
            df.to_csv(out_path, index=False)
            
            print(f"✓ Saved: {out_path}")
            print(df.head())
```

---

## Tuning Table Detection

### The Problem

By default, `page.extract_tables()` may miss tables with faint lines, overlapping text, or unusual layouts. You can tune detection via `table_settings`.

### Key Table Detection Strategies

pdfplumber offers different strategies for finding table edges:

```python
table_settings = {
    "vertical_strategy": "lines",      # 'lines' | 'text' | 'explicit'
    "horizontal_strategy": "text",     # 'lines' | 'text' | 'explicit'
    "intersection_x_tolerance": 5,
    "intersection_y_tolerance": 5,
    "snap_tolerance": 3,
    "join_tolerance": 3,
}

with pdfplumber.open(input_pdf) as pdf:
    page = pdf.pages[0]
    tables = page.find_tables(table_settings=table_settings)
    
    for table in tables:
        rows = table.extract()
        print(rows)
```

**Strategy Meanings:**

| Strategy | Use Case |
|----------|----------|
| `"lines"` | Table has clear ruling lines (boxes). Best for formal printed tables. |
| `"text"` | Table structure inferred from text positioning. Good for OCR'd text. |
| `"explicit"` | You provide explicit list of x/y positions for lines (advanced). |

**Tolerance Tuning:**

- `intersection_x_tolerance` / `intersection_y_tolerance`: How close line intersections must be to "snap" together (in points). Higher = more forgiving.
- `snap_tolerance` / `join_tolerance`: How close line fragments join (lower = stricter).

**Rule of thumb:** Start with `"text"` strategy and default tolerances. If results are poor, increase tolerances (+3 to +5 each) or switch to `"lines"`.

---

## Visual Debugging

### See What pdfplumber Detects

The best way to debug table detection is to **visualize** what pdfplumber found:

```python
import pdfplumber

input_pdf = "data/sample-invoice.ocr.pdf"

table_settings = {
    "vertical_strategy": "lines",
    "horizontal_strategy": "text",
    "intersection_x_tolerance": 5,
    "intersection_y_tolerance": 5,
}

with pdfplumber.open(input_pdf) as pdf:
    page = pdf.pages[0]
    
    # Convert page to image (150 DPI for clarity)
    im = page.to_image(resolution=150)
    
    # Overlay table detection on image
    im.debug_tablefinder(table_settings=table_settings)
    
    # Save the debug image
    im.save("debug_page0.png")
    print("✓ Debug image saved: debug_page0.png")
```

**Inspect the image:**
- Open `debug_page0.png` and look for:
  - **Green boxes** = detected tables (good!).
  - **Missed tables** = none detected (adjust `table_settings`).
  - **False positives** = tables detected where there are none (tighten tolerances).

### Iterative Tuning Workflow

1. Run debug script → inspect `debug_page0.png`.
2. Adjust `table_settings` (e.g., increase tolerances).
3. Re-run debug script.
4. Repeat until happy with visual results.
5. Then run full extraction with tuned `table_settings`.

---

## Common Troubleshooting

### Issue: `ocrmypdf` command not found

**Cause:** Virtual environment not activated or `ocrmypdf` not installed.

**Fix:**
```bash
source venv/bin/activate
pip install ocrmypdf
```

### Issue: Tesseract not found (ocrmypdf fails)

**Error:** `"Tesseract not found; install via system package manager."`

**Fix (macOS):**
```bash
brew install tesseract
ocrmypdf --version
```

### Issue: "qpdf/Constants.h file not found" (pikepdf install fails)

**Cause:** qpdf C/C++ headers missing.

**Fix:**
```bash
brew install qpdf pkg-config
pip install --no-binary :all: pikepdf
pip install -r requirements.txt
```

### Issue: No tables found by pdfplumber

**Cause:** PDF has no line-based structure or OCR quality is poor.

**Fix:**
1. Run the debug script (see [Visual Debugging](#visual-debugging)) and inspect `debug_page0.png`.
2. If tables are visible in the image but not detected:
   - Try `"horizontal_strategy": "lines"` (if there are clear horizontal lines).
   - Increase `intersection_x_tolerance` and `intersection_y_tolerance` (+5 to +10).
   - Lower `snap_tolerance` / `join_tolerance` (start at 1–2).
3. If OCR text is garbled:
   - Ensure the PDF is clear (high DPI scan).
   - Try `ocrmypdf --language` with correct language code.
   - For multi-language docs: `--language eng+spa` etc.

### Issue: CSV files have garbled or missing text

**Cause:** OCR quality; possibly wrong language specified.

**Fix:**
1. Inspect the OCRed PDF manually (open in a PDF reader) to confirm text is readable.
2. Re-run OCRmyPDF with:
   ```bash
   ocrmypdf --force-ocr --deskew --rotate-pages --language eng data/sample-invoice.pdf data/sample-invoice.ocr.pdf
   ```
3. Increase OCR DPI (advanced):
   ```bash
   ocrmypdf --output-type pdfa --deskew data/sample-invoice.pdf data/sample-invoice.ocr.pdf
   ```

### Issue: pdfplumber crashes or hangs

**Cause:** Very large PDF or corrupted file.

**Fix:**
- Process one page at a time instead of all pages:
  ```python
  with pdfplumber.open(input_pdf) as pdf:
      page = pdf.pages[0]  # process page 0 only
      tables = page.extract_tables()
  ```
- If OCRed PDF is corrupt, re-run `ocrmypdf` with `--clean` flag.

---

## Complete Example Script

Here's a full, ready-to-run script combining OCR and table extraction:

**File: `ocr_and_extract_tables.py`**

```python
"""
OCRmyPDF + pdfplumber: Scanned PDF → Tables → CSV

Usage:
    python ocr_and_extract_tables.py data/sample-invoice.pdf
    
Output:
    - data/sample-invoice.ocr.pdf (searchable PDF)
    - table_p<page>_<index>.csv (extracted tables)
    - debug_page0.png (visualization of table detection)
"""

import sys
import pdfplumber
import pandas as pd
import ocrmypdf

def main(input_pdf):
    # Step 1: OCR the PDF
    print(f"[Step 1] OCRing {input_pdf}...")
    ocr_output = input_pdf.replace(".pdf", ".ocr.pdf")
    
    try:
        ocrmypdf.ocr(
            input_pdf,
            ocr_output,
            deskew=True,
            rotate_pages=True,
            language="eng"
        )
        print(f"✓ OCRed PDF saved: {ocr_output}\n")
    except Exception as e:
        print(f"✗ OCRing failed: {e}")
        return
    
    # Step 2: Extract tables
    print(f"[Step 2] Extracting tables from {ocr_output}...")
    
    table_settings = {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "intersection_x_tolerance": 5,
        "intersection_y_tolerance": 5,
    }
    
    table_count = 0
    
    with pdfplumber.open(ocr_output) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            tables = page.find_tables(table_settings=table_settings)
            
            for ti, table in enumerate(tables, 1):
                rows = table.extract()
                
                if not rows:
                    continue
                
                # Save as CSV using pandas
                df = pd.DataFrame(rows[1:], columns=rows[0])
                out_path = f"table_p{pno}_{ti}.csv"
                df.to_csv(out_path, index=False)
                
                table_count += 1
                print(f"  ✓ Page {pno}, Table {ti}: {len(rows)} rows → {out_path}")
    
    print(f"\n✓ Extracted {table_count} tables.\n")
    
    # Step 3: Debug visualization (first page only)
    print(f"[Step 3] Generating debug visualization...")
    
    with pdfplumber.open(ocr_output) as pdf:
        page = pdf.pages[0]
        im = page.to_image(resolution=150)
        im.debug_tablefinder(table_settings=table_settings)
        im.save("debug_page0.png")
        print(f"✓ Debug image saved: debug_page0.png")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ocr_and_extract_tables.py <input_pdf>")
        sys.exit(1)
    
    input_pdf = sys.argv[1]
    main(input_pdf)
```

**Run it:**
```bash
python ocr_and_extract_tables.py data/sample-invoice.pdf
```

---

## Next Steps

1. **Create `ocr_and_extract_tables.py`** using the complete script above.
2. **Run it** on your sample PDF and inspect the output CSVs and debug image.
3. **Tune `table_settings`** based on the debug image if needed.
4. **Ask questions** if any step is unclear or results are unexpected!

---

## Quick Reference: Common Commands

```bash
# Activate venv
source venv/bin/activate

# Install packages
pip install -r requirements.txt

# OCR a PDF (CLI)
ocrmypdf --deskew --rotate-pages data/sample-invoice.pdf data/sample-invoice.ocr.pdf

# Run extraction script
python ocr_and_extract_tables.py data/sample-invoice.pdf

# Check what was extracted
ls -lh table_*.csv
cat table_p1_1.csv  # view first table
```

---

**Happy extracting! Ask if you run into any issues.** 🚀
