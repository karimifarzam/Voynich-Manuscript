"""Typeset the reports and assemble the original supplemental plates."""
from pathlib import Path
import subprocess
import sys
import pymupdf

from paths import BUILD, FONT_DIR, ROOT

HERE = Path(__file__).resolve().parent


def append_plates(body, plates, outline, filename):
    with pymupdf.open(BUILD / body) as doc:
        toc = doc.get_toc() + outline
        for relative in plates:
            with pymupdf.open(BUILD / relative) as plate:
                doc.insert_pdf(plate)
        doc.set_toc(toc)
        doc.save(BUILD / filename, deflate=True, garbage=3)


def main():
    for face in ('DejaVuSans','DejaVuSans-Bold','DejaVuSansMono','DejaVuSerif'):
        if not (FONT_DIR / (face + '.ttf')).is_file():
            raise SystemExit('Set VOYNICH_FONT_DIR to a directory containing the four DejaVu font files.')
    for name in ('root', 'captions', 'pools', 'plant', 'ring', 'foldout'):
        subprocess.run([sys.executable, HERE / f'plate_{name}.py'], check=True)
    with pymupdf.open(BUILD / 'plant-test-plate.pdf') as plate:
        for name, coords in [('roots', (29,108,759,297)), ('leaves', (29,370,759,520))]:
            pix = plate[0].get_pixmap(clip=pymupdf.Rect(coords), matrix=pymupdf.Matrix(2,2))
            pix.save(BUILD / (name + '.png'))
    for filename in ('atlas.py', 'survey.py', 'paired.py', 'decipherment.py', 'boundaries.py', 'mechanisms.py', 'spacing.py', 'visual_guide.py'):
        subprocess.run([sys.executable, HERE / filename], check=True)
    atlas_marks = [
        ('Cover and first herbal pages', 1), ('Herbal and transitional leaves', 9),
        ('Astronomical and zodiac diagrams', 21), ('Pools and figures', 23),
        ('Foldout and later herbal leaves', 26), ('Pharmaceutical pages', 30),
        ('Starred entries and end matter', 31), ('Plate 1. The fourth wheel on folio 72r', 36),
        ('Plate 2. The root on f18v and fragment 212', 37)]
    append_plates('atlas-body.pdf', ['foldout-supplement.pdf', 'figure-root-comparison.pdf'],
                  [[1, title, page] for title, page in atlas_marks], 'folio-atlas.pdf')
    titles = ['Paired plant captions', 'The four plant fragments', 'The joined basins', 'The spray across the fold']
    append_plates('paired-body.pdf', ['two-repeated-captions.pdf', 'paired-watercourses.pdf'],
                  [[1, title, i] for i, title in enumerate(titles, 9)], 'paired-readings.pdf')
    for name in ('voynich-study.pdf', 'folio-atlas.pdf', 'paired-readings.pdf', 'decipherment-study.pdf',
                 'boundary-study.pdf', 'mechanism-study.pdf', 'spacing-study.pdf', 'visual-guide.pdf'):
        with pymupdf.open(BUILD / name) as doc:
            print(f'{name}: {len(doc)} pages')


if __name__ == '__main__':
    main()
