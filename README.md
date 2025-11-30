# PDF Scraping & Table Extraction

Extract tables from PDF documents and convert them to CSV files. Currently works with searchable PDFs - OCR support coming soon.

## What it does

- Reads PDF files from an input folder
- Detects and extracts tables with structured data
- Falls back to text extraction for PDFs without clear table structure
- Saves everything as organized CSV files

## Installation

1. Clone this repo and navigate to the project directory
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic usage (uses default folders)
```bash
python pdf_to_csv.py
```
- Reads PDFs from `data/` folder
- Saves CSVs to `output/` folder

### Custom input folder
```bash
python pdf_to_csv.py --input_folder /path/to/pdfs
```

### Custom output folder
```bash
python pdf_to_csv.py --output_folder /path/to/output
```

### Both custom
```bash
python pdf_to_csv.py --input_folder /path/to/pdfs --output_folder /path/to/output
```

## Features

- **Table Detection**: Extracts structured tables from PDFs
- **Text Extraction**: Falls back to text parsing if tables aren't detected
- **Batch Processing**: Process multiple PDFs in one run
- **Detailed Output**: Shows progress and diagnostic info for each file
- **Flexible Paths**: Command-line arguments for custom input/output folders

## What's coming

- OCR support for scanned PDFs (using ocrmypdf)
- Better table detection for complex layouts
- Support for more file formats

## Troubleshooting

### No CSV files created?
The script will show you diagnostic info:
- Number of pages in each PDF
- Text detection status
- Table detection attempts

### System dependencies
If you plan to use OCR features in future updates, you'll need:
- tesseract
- Java
- qpdf
- pkg-config

For now, these aren't required unless you enable OCR mode.

## Project Structure

```
pdf_scraping/
├── pdf_to_csv.py          # Main script for table extraction
├── data/                  # Place your PDFs here
├── output/                # Extracted CSVs go here
├── requirements.txt       # Python dependencies
└── README.md
```