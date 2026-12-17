"""Check draft text against the published sample. Never writes game data."""
import argparse
import csv
import hashlib
import io
import re
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SOURCE = ("https://raw.githubusercontent.com/fubenlewis-hub/ps2-translator/"
          "a6f90b8e720682f4c4d13962b81be32b5dfe5312/demo/"
          "tm3_%E6%8F%90%E5%8F%96%E6%96%87%E6%9C%AC%E7%A4%BA%E4%BE%8B.csv")
SHA = "c88155b49029e1416b09c5c7b431abc785c6873711e1a823220306f5c4cdf7d2"
NAME = bytes.fromhex('08 1b 21 3c 00')
# Text skipped by the public sample before the first name on these pages.
# Keep the existing page IDs stable. Each digest covers the decoded prefix.
OPENINGS = {
    '1570166': (1570155, "I just can't figure ", "53f24f734e7083e2a1c48dcea6b1020b83f2c7c3092d283ae5dd34b968d7be9e"),
    '1635912': (1635872, "I was SO mad! ", "46c10d59ba8950b9793f59d5bb3375b39773e0cfb7c4c403de46eca7584a2793"),
    '1636767': (1636727, "Okay, that kind of bugged me. ", "cc704faefe9a31c42f4446da99b7a87e1b3d20aeab0cddb6f307beb64e289fa7"),
}


def reference(path):
    if path:
        data = path.read_bytes()
    else:
        with urlopen(SOURCE, timeout=30) as stream:
            data = stream.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError("Published reference checksum changed")
    rows = {}
    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline='')):
        key = row['id']
        if key in rows or key != f"{row['file']}#{int(row['offset'])}":
            raise ValueError(f"Duplicate or inconsistent source ID {key}")
        rows[key] = row['original']
    return rows


def check(row, original):
    key = row['id']
    if hashlib.sha256(original.encode()).hexdigest() != row['source_sha256']:
        raise ValueError(f"{key} changed Japanese text")
    en = row['translation']
    # {name} stands for a gap between text runs. It never counts as inserted text.
    if row.get('page'):
        if row['page'] != key.split('#')[1] and not en.startswith('{name}'):
            raise ValueError(f"{key} missing name between diary fragments")
        en = en.removeprefix('{name}')
    if not en.strip() or re.search(r'[^ -~\n]|[{}]', en):
        raise ValueError(f"{key} invalid draft text")
    if re.findall(r'%[sc]?|_', original) != re.findall(r'%[sc]?|_', en):
        raise ValueError(f"{key} changed formatting tokens")
    if en.count('\n') != original.count('\n'):
        raise ValueError(f"{key} changed hard line count")
    limit = len(original.encode('cp932'))
    used = len(en.encode('ascii'))
    if used > limit:
        raise ValueError(f"{key} needs {used} bytes, extract has {limit}")
    return limit, used


def collect(source, folder=ROOT/'english'):
    rows = {}
    pages = {}
    last_page, last_offset = None, -1
    for path in sorted(folder.glob('*.csv')):
        with path.open(encoding='utf-8', newline='') as stream:
            for row in csv.DictReader(stream):
                key = row['id']
                if key in rows or key not in source:
                    raise ValueError(f"Duplicate or missing ID {key}")
                page = row.get('page')
                if path.stem == 'diary':
                    offset = int(key.split('#')[1])
                    if (not page or offset <= last_offset
                            or (page != last_page and key != 'DATA5.BIN#' + page)):
                        raise ValueError(f"{key} incorrect diary grouping")
                    last_page, last_offset = page, offset
                    pages.setdefault(page, []).append(row['translation'].replace('\n', ' '))
                limit, used = check(row, source[key])
                rows[key] = dict(section=path.stem, id=key, original=source[key],
                                 draft=row['translation'], page=page or '',
                                 original_bytes=limit, draft_bytes=used,
                                 original_lines=source[key].count('\n') + 1,
                                 draft_lines=row['translation'].count('\n') + 1)
    if not rows:
        raise ValueError('No translations loaded')
    return list(rows.values()), {
        p: (OPENINGS[p][1] if p in OPENINGS else '') + ''.join(parts)
        for p, parts in pages.items()}


def verify_game(rows, path):
    """Only compare the bytes specified by the source. No scanning or shifting."""
    with ExitStack() as stack:
        if path.is_dir():
            def get_file(name):
                return stack.enter_context((path / name).open('rb'))
        else:
            import pycdlib
            disc = pycdlib.PyCdlib()
            disc.open(str(path))
            stack.callback(disc.close)

            def get_file(name):
                return stack.enter_context(disc.open_file_from_iso(iso_path='/'+name+';1'))

        files = {name: get_file(name) for name in ('SLPM_650.80', 'DATA5.BIN')}
        mismatches = []
        for row in rows:
            name, offset = row['id'].split('#')
            f = files[name]
            f.seek(int(offset))
            expected = row['original'].replace('\n', '\r').encode('cp932')
            if f.read(len(expected)) != expected:
                mismatches.append(row['id'])
            if row.get('page'):
                verify_diary(f, row, int(offset))
        if mismatches:
            raise ValueError(f"{len(mismatches)} mismatches, first 5: {mismatches[:5]}")


def verify_diary(f, row, offset):
    f.seek(offset - len(NAME))
    if (f.read(len(NAME)) == NAME) != row['draft'].startswith('{name}'):
        raise ValueError(f"{row['id']} name command mismatch")
    if str(offset) == row['page'] and row['page'] in OPENINGS:
        start, _, digest = OPENINGS[row['page']]
        f.seek(start)
        prefix = f.read(offset - len(NAME) - start).removesuffix(b'\r')
        if hashlib.sha256(prefix.decode('cp932').encode()).hexdigest() != digest:
            raise ValueError(f"{row['id']} diary opening changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='local original export CSV (default fetches pinned sample)')
    parser.add_argument('--game', type=Path, help='ISO or directory with unpacked game files')
    parser.add_argument('--sheet', type=Path, help='write a new Japanese/English review sheet')
    parser.add_argument('--diary', type=Path, help='write joined diary pages as Markdown')
    parser.add_argument('--bridge', type=Path, help='write the eight Marine Bridge selections')
    args = parser.parse_args()
    rows, pages = collect(reference(args.source))
    print(f"{len(rows)} checked entries, {len(pages)} diary pages")
    print(dict(Counter(row['section'] for row in rows)))
    if args.game:
        verify_game(rows, args.game)
        print("All source strings matched game bytes at their listed offsets.")
    if args.bridge:
        selected = [
            ('Yukiko Makihara', '1573927'), ('Chitose Aizawa', '1753635'),
            ('Rika Kawai', '1635495'), ('Mari Oda', '1695615'),
            ('Emi Tachibana', '1827361'), ('Kazumi Watarai', '1983649'),
            ('Serika Shinjo', '1931890'), ('Hotaru Izumi', '2030264'),
        ]
        with args.bridge.open('x', encoding='utf-8') as stream:
            print("# Marine Bridge\n", file=stream)
            print("Eight diary entries from Tokimeki Memorial 3. Each comes from a different possible date. "
                  "I used Haru for the player and inferred the writers from the surrounding entries.\n", file=stream)
            for name, page in selected:
                print(f"## {name}\n\n<!-- DATA5.BIN#{page} -->\n{pages[page].replace('{name}', 'Haru')}\n", file=stream)
    if args.sheet:
        with args.sheet.open('x', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    if args.diary:
        with args.diary.open('x', encoding='utf-8') as stream:
            print('# Tokimeki Memorial 3\n\n## Diary entries\n', file=stream)
            print('These are alternate outcomes from different dates. '
                  'The player goes by Haru in this reading copy. '
                  'The 88 name markers match a repeated command on the Japanese disc. '
                  'The exact form of the name still needs an in-game check.\n', file=stream)
            for page, body in pages.items():
                print(f"<!-- DATA5.BIN#{page} -->\n{body.replace('{name}', 'Haru')}\n", file=stream)


if __name__ == '__main__':
    main()
