import pdfplumber
import pandas as pd
tables = []
with pdfplumber.open('data/wordpress-pdf-invoice-plugin-sample.pdf') as pdf:
    for page in pdf.pages:
        extracted_tables = page.extract_tables({
            'vertical_strategy': 'text',
            'horizontal_strategy': 'text',
            'intersection_tolerance': 10,
        })
       # tables.extend(extracted_tables)

        if extracted_tables:
            for table in extracted_tables:
                tables.append({
                    'page' : pdf.pages.index(page) + 1,
                    'table' : table
                })

for table in tables:
    print( 'page:', table['page'])
    print(pd.DataFrame(table['table']))
