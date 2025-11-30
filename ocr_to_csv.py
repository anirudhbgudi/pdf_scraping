#a python script that reads any kind of pdf document and extacts all the text from it into a csv file

import ocrmypdf
import csv
import os
import pdfplumber
import pandas as pd
import argparse
from pathlib import Path

# Define input and output file paths
input_folder = None
output_folder = None

# input_pdf = " "
# ocr_pdf = " "
# output_csv = " "


#convert scanned pdf to searchable pdf using OCR
def perform_ocr(input_pdf, ocr_pdf):
    ocrmypdf.ocr(input_pdf, ocr_pdf, force_ocr=True, deskew=True, rotate_pages=True, language='eng'  )
    return ocr_pdf

# Debug function to inspect PDF content
def inspect_pdf(pdf_path):
    print(f"\n🔍 Inspecting PDF: {Path(pdf_path).name}")
    with pdfplumber.open(pdf_path) as pdf:
        print(f"   Total pages: {len(pdf.pages)}")
        
        for pno, page in enumerate(pdf.pages[:2], 1):  # Check first 2 pages
            print(f"\n   Page {pno}:")
            
            # Check for text
            text = page.extract_text()
            if text:
                print(f"     ✓ Text found ({len(text)} chars)")
            else:
                print(f"     ✗ No text extracted")
            
            # Check for tables
            tables = page.extract_tables()
            print(f"     Tables detected: {len(tables)}")
            
            # Check for lines/shapes (table structure)
            h_lines = len(page.horizontal_edges)
            v_lines = len(page.vertical_edges)
            print(f"     Horizontal lines: {h_lines}, Vertical lines: {v_lines}")
            
            # Check for words/chars
            words = page.extract_words()
            print(f"     Words found: {len(words)}")

# Extract tables from the OCR-processed PDF and write to CSV files

def extract_tables_to_csv(ocr_pdf, output_folder):
    with pdfplumber.open(ocr_pdf) as pdf:
        print(f"  Total pages: {len(pdf.pages)}")
        total_tables = 0
        
        for pno, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            print(f"  Page {pno}: Found {len(tables)} table(s)")
            
            for ti, tab in enumerate(tables, 1):
                if not tab:
                    continue  # Skip empty tables
                
                # Convert list of rows to DataFrame
                df = pd.DataFrame(tab[1:], columns=tab[0])  # First row as headers
                
                pdf_stem = Path(ocr_pdf).stem
                output_csv = output_folder / f"{pdf_stem}_table_p{pno}_{ti}.csv"
                df.to_csv(str(output_csv), index=False)
                total_tables += 1
                
                print(f"    ✓ Saved: {output_csv}")
        
        if total_tables == 0:
            print(f"  ⚠️  No tables found in {Path(ocr_pdf).name}")
    

# Main function to run the OCR and extraction process
def main(input_folder, output_folder):

    output_folder.mkdir(parents=True, exist_ok=True)

    pdf_files = list(input_folder.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in the input folder.")
        return
    
    print(f" Found {len(pdf_files)} PDF files.")

    for pdf_file in pdf_files:
        print(f"\n Processng: {pdf_file.name}")
        
        # First inspect the original PDF
        inspect_pdf(pdf_file)

        #create OCR version of the pdf 
        ocr_pdf = output_folder / f"{pdf_file.stem}.ocr.pdf"
        print(f" Running OCR...")
        perform_ocr(str(pdf_file), str(ocr_pdf))
        
        # Then inspect the OCR'd PDF
        inspect_pdf(ocr_pdf)

        #Extract tables to csv
        print(f"Extracting tables to CSV...")
        extract_tables_to_csv(ocr_pdf, output_folder)

        print(f" Completed processing: {pdf_file.name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract all the tables from the given PFDs in a folder to CSV")

    parser.add_argument("--input_folder", type=str, default="data", help="Path to the input folder containing PDF files")
    parser.add_argument("--output_folder", type=str, default="output", help="Path to the output folder to save CSV files")

    args = parser.parse_args()

    input_folder = Path(args.input_folder)
    output_folder = Path(args.output_folder)

    #validate if path is correct
    if not input_folder.exists():
        print("Path to input folder is incorrect / does not exist. Please rerun the script with correct path.")

    #run the main function
    main(input_folder, output_folder)

