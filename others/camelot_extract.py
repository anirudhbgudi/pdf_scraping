import camelot

lattice_tables = camelot.read_pdf('data/wordpress-pdf-invoice-plugin-sample.pdf', pages='all', flavor='lattice', suppress_stdout=False)
stream_tables = camelot.read_pdf('data/wordpress-pdf-invoice-plugin-sample.pdf', pages='all', flavor='stream', suppress_stdout=False)

for table in lattice_tables:
    print('Lattice Table')
    print(table.df)

for table in stream_tables:
    print('stream Table')
    print(table.df)