"""Reconstruct the two local inputs and verify the recorded checks. No network or source text export."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT.parents[3] / "library"


def digest(buf):
    return hashlib.sha256(buf).hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def require(pass_condition, field):
    if not pass_condition:
        raise ValueError(field)


def read_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    pins = load(ROOT / 'pins.json')
    for filename, expected in pins['records'].items():
        require(digest((ROOT / filename).read_bytes()) == expected, filename)
    idx = {row["path"]: row for row in read_csv(LIB / "docs/chapter_index.csv")}
    evidence = load(LIB / 'src/knowledge/candidate-packs/kx2/evidence.json')["spans"]
    evidence_files = {s['path'] for s in evidence}
    cases = {}
    for n, meta, names in [(1, 'selected', ['jade','pine','lake']), (2, 'phase2', ['wind','river','rock'])]:
        folder = ROOT / f'round{n}'
        sample = load(folder / f'{meta}.json')
        answers = [load(folder / (name + '.json')) for name in names]
        blocks = []
        for i, item in enumerate(sample, 1):
            tag = item['tag']
            key = tag if n == 1 else str(i)
            filename = item["path"]
            row = idx[filename]
            buf = (LIB / filename).read_bytes()
            require(digest(buf) == row["sha256"] == item["sha"], filename)
            require(filename not in evidence_files, filename)
            require((row["volume"][1],row["file_chapter_number"],row["heading_chapter_number"],row["title"]) ==
                    (str(item["vol"]),str(item["file"]),str(item["file"]),item["title"]), filename)
            lines = buf.decode("utf-8-sig").splitlines()
            a,b = item['start'],item['end']
            require(2 <= a <= b <= len(lines) and b-a==9, tag)
            if n == 1:
                blocks.append(tag+'\n'+'\n'.join(f'{j} {lines[j-1].strip()}' for j in range(a,b+1)))
            else:
                blocks.append(f'材料{i} 跟踪第{a}–{b}行\n'+'\n'.join(f'{j} {line.strip()}' for j,line in enumerate(lines,1)))
            for nr, answer in enumerate(answers):
                entries = answer[key]['facts' if nr<2 else 'points']
                require(0<len(entries)<=5 if n==1 and nr<2 else len(entries)==3, (tag,nr))
                for rec in entries:
                    if n==1:
                        require(a <= rec[0] <= rec[1] <= b, rec)
                    else:
                        import re
                        for line in re.findall(r'\d+',rec[0]):
                            require(a<=int(line)<=b, rec)
                        for line in re.findall(r'\d+',rec[2 if nr<2 else 1]):
                            require(1<=int(line)<=len(lines), rec)
            for j in range(1,4):
                cases[f'{n}{tag}{j}']=tuple(len(answer[key]['facts']) for answer in answers[:2])
        require(digest(('\n\n'.join(blocks)+'\n').encode()) == pins['packets'][n-1], n)
    scores=read_csv(ROOT/'scores.csv')
    require(len(scores)==len(cases) and {s['题'] for s in scores}==set(cases), 'all points')
    for s in scores:
        for field,maximum in zip(['读者一','读者二'],cases[s['题']]):
            require(all(1<=int(i)<=maximum for i in s[field].lstrip('~').split('+') if i!='U'), s)
    groups = {
        '第一轮新段 A、C、D、E、F，只给十行': '1A 1C 1D 1E 1F',
        '第一轮 B，旧笔记提过，单列': '1B',
        '第二轮 G、H、I，提供同章全文的新段': '2G 2H 2I',
        '第二轮 C、E，已知问题换人复测': '2C 2E',
    }
    report = (ROOT / 'README.md').read_text(encoding='utf-8').splitlines()
    rows = [[c.strip() for c in line.strip('|').split('|')]
            for line in report if line.startswith('| 第一轮') or line.startswith('| 第二轮')]
    require(len(rows) == len(groups) and {r[0] for r in rows} == set(groups), 'README samples')
    require({k for group in groups.values() for k in group.split()} ==
            {k[:2] for k in cases}, 'sample coverage')
    for name, *published in rows:
        group = groups[name].split()
        subset = [s for s in scores if s['题'][:2] in group]
        one, two = [{s['题'] for s in subset if not s[f].startswith('~')}
                    for f in ('读者一', '读者二')]
        counts = [len(subset), len(one), len(two), len(one & two), len(one | two)]
        require(list(map(str, counts)) == published, ('README counts', name, counts, published))
        print(name, '总点数/读者一/读者二/共同/并集', *counts)


if __name__ == '__main__':
    verify()
