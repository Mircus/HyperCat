"""Assemble the book using the preserved v0.1 interior and editable additions.

Requires pypdf.  Run: python build_book.py --version v0.4
Beforehand, compile the corresponding cover and supplement TeX sources twice.
The original v0.1 interior has no recovered LaTeX source; it is preserved
as PDF pages. The replacement cover and v0.4 supplement are editable.
"""
from argparse import ArgumentParser
from pathlib import Path
from pypdf import PdfReader, PdfWriter

parser = ArgumentParser(description=__doc__)
parser.add_argument('--version', choices=('v0.3', 'v0.4'), default='v0.4')
args = parser.parse_args()
base = Path(__file__).resolve().parent
suffix = 'v03' if args.version == 'v0.3' else 'v04'
original = PdfReader(base / 'Higher_Categories_as_Data_Structures_v0.1.pdf')
cover = PdfReader(base / ('HCDS_' + suffix + '_cover.pdf'))
supplement = PdfReader(base / ('HCDS_' + suffix + '_supplement.pdf'))
if len(original.pages) != 41 or len(cover.pages) != 1 or len(supplement.pages) < 2:
    raise ValueError('Unexpected source pagination; check the input editions')
writer = PdfWriter()
writer.add_page(cover.pages[0])
for page in original.pages[1:]:
    writer.add_page(page)
for page in supplement.pages[1:]:
    writer.add_page(page)
writer.add_metadata({
    '/Title': 'Higher Categories as Data Structures (' + args.version + ')',
    '/Author': 'Mirco A. Mannucci',
    '/Subject': 'Preserved original 0.1 interior plus verified ' + args.version + ' supplement',
})
output = base / ('Higher_Categories_as_Data_Structures_' + args.version + '.pdf')
with output.open('wb') as fh:
    writer.write(fh)
print('Assembled', len(writer.pages), 'pages:', output)
