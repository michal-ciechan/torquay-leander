"""Parse the Swim England South West regional qualifying times PDF into JSON.

Usage: python scripts/parse-regional-times.py <pdf> <out.json>
Reads word positions: each numeric word is mapped to the nearest CQT/QT header column; a value
that sits between a CQT and QT pair (the merged 800/1500 cells) is a long course consideration time.
"""
import fitz, json, re, sys

AGES_P1 = ['11/12', '13', '14']
AGES_P2 = ['15', '16', '17', '18+']
EVENTS = {
    'FC': 'Freestyle', 'Back': 'Backstroke', 'Breast': 'Breaststroke', 'Fly': 'Butterfly', 'IM': 'Ind Medley',
}

def norm(t):
    t = t.replace(':', '.').replace('..', '.')
    parts = t.split('.')
    if len(parts) == 3:
        m, s, h = parts
        return f"{int(m)}:{s}.{h}", int(m) * 60 + int(s) + int(h) / 100
    s, h = parts
    return f"{s}.{h}", int(s) + int(h) / 100

def parse_page(page, ages):
    words = page.get_text('words')
    hdr_words = [w for w in words if w[4] in ('CQT', 'QT') and w[1] < 150]
    hdr = sorted(((w[0] + w[2]) / 2, w[4]) for w in hdr_words)
    top = max(w[3] for w in hdr_words)
    assert len(hdr) == len(ages) * 4, (len(hdr), ages)
    # Event labels: e.g. '50' + 'FC' on the same line at the far left.
    labels = {}
    for x0, y0, x1, y1, t, *_ in words:
        if x0 < 140 and re.fullmatch(r'\d+', t):
            same = [w for w in words if abs(w[1] - y0) < 2 and w[0] > x0 and w[0] < hdr[0][0] - 30]
            if same:
                labels[(y0 + y1) / 2] = (int(t), EVENTS[same[0][4]])
    # Numeric lines, grouped by y. Page 2 has no LC/SC labels, so within each event the upper
    # line is long course and the lower one short course (800/1500 have only the LC line).
    left = hdr[0][0] - 35
    nums = [w for w in words if w[0] > left and re.fullmatch(r'[\d.:]+', w[4]) and '.' in w[4] and w[1] > top]
    lines = {}
    for w in nums:
        yc = round((w[1] + w[3]) / 2)
        key = next((k for k in lines if abs(k - yc) < 3), yc)
        lines.setdefault(key, []).append(w)
    by_event = {}
    for yc in sorted(lines):
        ev = min(labels.items(), key=lambda kv: abs(kv[0] - yc))[1]
        by_event.setdefault(ev, []).append(yc)
    rows = []
    for ev, ys in by_event.items():
        assert len(ys) <= 2, (ev, ys)
        for course, yc in zip(('LC', 'SC'), ys):
            cells = []
            for w in lines[yc]:
                xc = (w[0] + w[2]) / 2
                i = min(range(len(hdr)), key=lambda k: abs(hdr[k][0] - xc))
                cells.append((xc, i, abs(hdr[i][0] - xc) > 15, w[4]))
            rows.append((ev, course, cells))
    return hdr, rows

def main(pdf, out):
    doc = fitz.open(pdf)
    data = {}
    for page, ages in ((doc[0], AGES_P1), (doc[1], AGES_P2)):
        hdr, rows = parse_page(page, ages)
        for (dist, stroke), course, cells in rows:
            key = (dist, stroke)
            for xc, i, merged, raw in cells:
                if merged:  # value between CQT and QT of one group
                    group = min(range(len(hdr) // 2), key=lambda g: abs((hdr[2 * g][0] + hdr[2 * g + 1][0]) / 2 - xc))
                    kind = 'cqt'; qt_only = False
                else:
                    group = i // 2; kind = hdr[i][1].lower()
                age = ages[group // 2]; sex = 'male' if group % 2 == 0 else 'female'
                txt, secs = norm(raw)
                data.setdefault(key, {}).setdefault(course, {}).setdefault(sex, {}).setdefault(age, {})[kind] = {'time': txt, 'seconds': round(secs, 2)}
    all_ages = AGES_P1 + AGES_P2
    events = []
    order = ['Freestyle', 'Backstroke', 'Butterfly', 'Breaststroke', 'Ind Medley']
    for (dist, stroke) in sorted(data, key=lambda k: (order.index(k[1]), k[0])):
        name = f"{dist}m {stroke if stroke != 'Ind Medley' else 'Individual Medley'}"
        courses = []
        for course in ('SC', 'LC'):
            c = data[(dist, stroke)].get(course)
            if not c: continue
            courses.append({'course': '25m' if course == 'SC' else '50m',
                            **{sex: [c.get(sex, {}).get(a, {}) for a in all_ages] for sex in ('male', 'female')}})
        events.append({'name': name, 'distance': dist, 'stroke': stroke, 'courses': courses})
    res = {'source': '2027 Regional Championship Qualifying Times South West.pdf',
           'window': {'from': '2026-06-01', 'to': '2027-04-06'}, 'ageBands': all_ages, 'events': events}
    json.dump(res, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    # Sanity checks
    n = 0
    for ev in events:
        for c in ev['courses']:
            for sex in ('male', 'female'):
                for a, cell in zip(all_ages, c[sex]):
                    n += len(cell)
                    if 'qt' in cell and 'cqt' in cell and cell['qt']['seconds'] > cell['cqt']['seconds']:
                        print('QT slower than CQT:', ev['name'], c['course'], sex, a, cell)
                    if not cell: print('empty:', ev['name'], c['course'], sex, a)
    print(len(events), 'events,', n, 'times')

main(*sys.argv[1:])
