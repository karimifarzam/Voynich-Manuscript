"""Test literal word-initial transfer of two proposed Latin cipher values.
Requires Python 3.10+ and lxml. Run: python test_transfer.py --output results.
Use --inputs for local IVTFF files. --latin-cache may hold copies of downloaded
HTML; it is populated on demand. Byte checks on EVA are in text-analysis/corpus/analyze.py.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin

from lxml import html

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corpus"))
from analyze import SECTIONS, SOURCES, parse, read_source, write_csv

ALBERTI = "De pictura"
PETRUS = "De balneis Puteolanis"
WIKIBOOK = "https://api.wikimedia.org/core/v1/wikisource/la/page/De_pictura%2FLiber_{}/html"
ALIM = ("http://www.alim.dfll.univr.it/alim/letteratura.nsf/"
        "430c876ec415252ec12569950039071a/203addc7a0b0e680c1257016005f62b4!OpenDocument")


def read_url(url, filename, cache):
    path = cache / filename if cache else None
    if path and path.exists():
        return path.read_bytes()
    request = urllib.request.Request(url, headers={"User-Agent":"Historical-text-comparison/1.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        data = response.read()
    if path:
        cache.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return data


def latin_words(text):
    text = text.lower().replace("æ","ae").replace("œ","oe")
    text = unicodedata.normalize("NFKD",text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"[a-z]+",text)


def control_sections(cache):
    for name, low, high in [("I",1,24), ("II",25,50), ("III",51,63)]:
        url = WIKIBOOK.format(name)
        doc = html.fromstring(read_url(url, "alberti-"+name, cache).decode("utf-8"))
        paragraphs = []
        for el in doc.xpath("//p"):
            t = el.text_content().strip()
            match = re.match(r"(\d+)\.\s*(.+)",t,re.S)
            if match:
                paragraphs.append((int(match[1]), match[2]))
        assert [n for n,_ in paragraphs] == list(range(low, high+1))
        for n,t in paragraphs:
            yield ALBERTI, name+"."+str(n), latin_words(t), url

    catalog = html.fromstring(read_url(ALIM,"univr",cache).decode("utf-8"))
    links = [(a.text_content().strip().split()[1],urljoin(ALIM,a.get("href")))
             for a in catalog.xpath("//a[@href]") if a.text_content().strip().startswith("Poesia ")]
    assert [n for n,url in links] == ["Prologus"]+[str(n) for n in range(1,34)]

    def read_poem(pair):
        n,url = pair
        doc = html.fromstring(read_url(url, "petrus-"+n, cache).decode("utf-8"))
        # The long Latin-bearing cell is separate from the line-number column.
        body = doc.xpath('//td[@class="normale"]')[1].text_content().strip()
        header = re.match(r"^(?:[IVX]+\.\s*)?\[[^\]]+\]\s*(?:-\s*)?", body)
        assert header, (n, body[:50])
        body = body[header.end():].replace("[","").replace("]","")
        return PETRUS,n,latin_words(body),url
    with ThreadPoolExecutor(max_workers=4) as pool:
        yield from pool.map(read_poem,links)


def saved_sections(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            section = json.loads(line)
            yield section["work"], section["section"], section["words"].split(), section["url"]


def frequency(text, subset, spacing, counter, prefix):
    total = counter.total()
    matched = sum(count for word,count in counter.items() if word.startswith(prefix))
    return {"text_or_edition":text,"subset":subset,"spacing":spacing,"prefix":prefix,
            "start_count":matched,"token_count":total,
            "percent":round(100*matched/total,4) if total else ""}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path)
    controls = parser.add_mutually_exclusive_group()
    controls.add_argument("--latin-cache",type=Path)
    controls.add_argument("--latin-snapshot",type=Path,help="Normalized, attributed Latin sections for offline replay")
    parser.add_argument("--output",type=Path,default=Path("results"))
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    summary,detail = [],[]
    latin=defaultdict(Counter)
    book_counts=defaultdict(Counter)
    words_by_text=defaultdict(list)
    sections = saved_sections(args.latin_snapshot) if args.latin_snapshot else control_sections(args.latin_cache)
    for title, unit, words, url in sections:
        counter=Counter(words)
        latin[title].update(counter)
        if title==ALBERTI:
            book_counts[unit.split(".")[0]].update(counter)
        words_by_text[title].extend(words)
        detail.append({"work":title,"section":unit,"tokens":len(words),
                       "initial_qua":sum(w.startswith("qua") for w in words),
                       "initial_q_includes_qua":sum(w.startswith("q") for w in words),
                       "normalized_words_sha256":hashlib.sha256(" ".join(words).encode()).hexdigest(),
                       "source":url})
    for title,counter in latin.items():
        for prefix in ["qua","q"]:
            summary.append(frequency(title,"full selected Latin body","as edited",counter,prefix))
    for name,counter in book_counts.items():
        for prefix in ["qua","q"]:
            summary.append(frequency(ALBERTI,"book "+name,"as edited",counter,prefix))

    for edition in SOURCES:
        raw=read_source(edition,args.inputs)
        for spacing in (["doubtful spaces split","doubtful spaces joined"]
                        if edition.startswith("ZL") else ["as transcribed"]):
            pages=parse(raw,split_commas=spacing!="doubtful spaces joined")
            by_class=defaultdict(Counter)
            total=Counter()
            for page in pages.values():
                total.update(page["prose"])
                by_class[page["vars"]["I"]].update(page["prose"])
            summary.append(frequency(edition,"all paragraph loci",spacing,total,"qo"))
            for k,counter in by_class.items():
                summary.append(frequency(edition,SECTIONS[k],spacing,counter,"qo"))

    expected = {
        ALBERTI: "63d11694dca1761e736db6b76d34690b13f4d4fe04b1d688f655fc1b5f75b555",
        PETRUS: "be00f7925c8f8651ffca230d029166ded8573099556448fec8010c65d898e21c",
    }
    for title, words in words_by_text.items():
        actual = hashlib.sha256(" ".join(words).encode()).hexdigest()
        if actual != expected[title]:
            raise ValueError(f"Normalized source text changed for {title}: {actual}")
        print(title,len(words),actual)
    write_csv(args.output/"prefix-counts.csv",summary)
    write_csv(args.output/"latin-sections.csv",detail)


if __name__=="__main__":
    main()
