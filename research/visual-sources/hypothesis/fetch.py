"""Fetch the Yale details listed in crops.csv through the library's IIIF image service.

Each row gives a Yale image identifier and a pixel rectangle on the full photograph.
Run from the repository root:
    python research/visual-sources/hypothesis/fetch.py
"""
import csv
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'https://collections.library.yale.edu/iiif/2/{yale_oid}/{x},{y},{w},{h}/{size}/0/default.jpg'


def main():
    with (HERE / 'crops.csv').open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            longest = min(int(row['longest_px']), max(int(row['w']), int(row['h'])))
            size = f'{longest},' if int(row['w']) >= int(row['h']) else f',{longest}'
            target = HERE / f"{row['name']}.jpg"
            urllib.request.urlretrieve(URL.format(size=size, **row), target)
            print(target.name)


if __name__ == '__main__':
    main()
