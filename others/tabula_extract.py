import tabula
import pandas as pd

tables = tabula.read_pdf( 'data/wordpress-pdf-invoice-plugin-sample.pdf', pages='all', multiple_tables=True, lattice=True, stream=True, guess=False, pandas_options={'header': None})

for table in tables:
    print(table)