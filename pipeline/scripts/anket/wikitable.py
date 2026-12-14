"""Minimal MediaWiki table -> grid parser (handles rowspan/colspan, refs, links).
Input wikitext is treated as untrusted data: we only do string processing."""
import re

MONTHS = {
    # Turkish
    'oca': 1, 'ocak': 1, 'şub': 2, 'şubat': 2, 'mar': 3, 'mart': 3, 'nis': 4, 'nisan': 4,
    'may': 5, 'mayıs': 5, 'haz': 6, 'haziran': 6, 'tem': 7, 'temmuz': 7, 'ağu': 8, 'ağustos': 8,
    'eyl': 9, 'eylül': 9, 'eki': 10, 'ekim': 10, 'kas': 11, 'kasım': 11, 'ara': 12, 'aralık': 12,
    # English
    'jan': 1, 'january': 1, 'feb': 2, 'february': 2, 'march': 3, 'apr': 4, 'april': 4,
    'jun': 6, 'june': 6, 'jul': 7, 'july': 7, 'aug': 8, 'august': 8, 'sep': 9, 'sept': 9,
    'september': 9, 'oct': 10, 'october': 10, 'nov': 11, 'november': 11, 'dec': 12, 'december': 12,
}


def tr_lower(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower()


def strip_markup(s):
    s = re.sub(r'<ref[^>/]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    # remove templates like {{efn|...}}, {{refn|...}}, {{Refn...}} (nested-safe-ish)
    for _ in range(5):
        s2 = re.sub(r'\{\{(?:efn|refn|Refn|ref|sfn|Efn|not|dn|cn|nobr|nowrap)[^{}]*\}\}', '', s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r'\{\{(?:nowrap|nobr|Nowrap)\|([^{}]*)\}\}', r'\1', s)
    s = re.sub(r'\{\{(?:N/A|n/a|NA)\}\}', '', s)
    for _ in range(5):
        s2 = re.sub(r'\{\{[^{}]*\}\}', '', s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[https?://\S+\s+([^\]]*)\]', r'\1', s)
    s = re.sub(r'\[https?://\S+\]', '', s)
    s = re.sub(r"'{2,}", '', s)
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace('&nbsp;', ' ').replace('&ndash;', '–').replace('&mdash;', '—')
    return s.strip()


def split_top(s, sep):
    """split on sep at top level (outside [[ ]], {{ }}, [ ])."""
    out, depth, cur, i = [], 0, '', 0
    while i < len(s):
        two = s[i:i + 2]
        if two in ('[[', '{{'):
            depth += 1; cur += two; i += 2; continue
        if two in (']]', '}}'):
            depth = max(0, depth - 1); cur += two; i += 2; continue
        if s.startswith(sep, i) and depth == 0:
            out.append(cur); cur = ''; i += len(sep); continue
        cur += s[i]; i += 1
    out.append(cur)
    return out


def parse_cell(raw):
    parts = split_top(raw, '|')
    attrs, content = '', raw
    if len(parts) >= 2 and ('=' in parts[0] or parts[0].strip() == '') and '[' not in parts[0]:
        attrs, content = parts[0], '|'.join(parts[1:])
    else:
        m0 = re.match(r'^\s*((?:(?:rowspan|colspan|style|class|align)\s*=\s*"?[^"\s{]*"?\s*)+)(\{\{.*)$', content, re.S)
        if m0:
            attrs, content = m0.group(1), m0.group(2)
    cs = re.search(r'colspan\s*=\s*"?(\d+)', attrs)
    rs = re.search(r'rowspan\s*=\s*"?(\d+)', attrs)
    return {
        'raw': content, 'text': strip_markup(content), 'attrs': attrs,
        'colspan': int(cs.group(1)) if cs else 1, 'rowspan': int(rs.group(1)) if rs else 1,
    }


def tables(wikitext):
    """yield (start_line, table_text) for top-level tables."""
    lines = wikitext.split('\n')
    depth, buf, start = 0, [], 0
    for n, ln in enumerate(lines):
        st = ln.lstrip()
        if st.startswith('{|'):
            if depth == 0:
                buf, start = [], n
            depth += 1
        if depth > 0:
            buf.append(ln)
        if st.startswith('|}'):
            depth -= 1
            if depth == 0:
                yield start + 1, '\n'.join(buf)


def _acik(raw):
    """Hücre metninde kapanmamış {{ … }} ya da <ref> var mı"""
    if raw.count('{{') > raw.count('}}'):
        return True
    return len(re.findall(r'<ref(?:\s[^>]*)?>', raw)) > raw.count('</ref>')


def table_rows(ttext):
    """return list of rows; each row: dict(attrs, cells=[{text,raw,header,...}])"""
    lines = ttext.split('\n')[1:]
    rows, cur = [], None
    for ln in lines:
        st = ln.strip()
        if st.startswith('|}'):
            break
        if st.startswith('|-'):
            cur = {'attrs': st[2:], 'cells': []}
            rows.append(cur)
            continue
        if st.startswith('|+'):
            continue
        if cur is None:
            cur = {'attrs': '', 'cells': []}
            rows.append(cur)
        # Önceki hücrede açık kalan şablon ya da <ref> (ör. çok satırlı {{Web kaynağı |url=… }}): "|" ile başlayan
        # satırlar şablon parametresidir, yeni hücre değil
        if cur['cells'] and _acik(cur['cells'][-1]['raw']):
            cur['cells'][-1]['raw'] += '\n' + ln
            cur['cells'][-1]['text'] = strip_markup(cur['cells'][-1]['raw'])
            continue
        if st.startswith('!') or st.startswith('|'):
            hdr = st.startswith('!')
            body = st[1:]
            pieces = split_top(body, '!!' if hdr else '||') if True else [body]
            if hdr and len(pieces) == 1:
                pieces = split_top(body, '||')
            for p in pieces:
                c = parse_cell(p)
                c['header'] = hdr
                cur['cells'].append(c)
        elif cur['cells']:
            cur['cells'][-1]['raw'] += '\n' + ln
            cur['cells'][-1]['text'] = strip_markup(cur['cells'][-1]['raw'])
    return [r for r in rows if r['cells']]


def grid(rows):
    """expand rowspan/colspan into a rectangular-ish grid of cell dicts."""
    out, pending = [], {}  # pending[col] = (cell, remaining)
    for r in rows:
        line, col = [], 0
        cells = list(r['cells'])
        while cells or col in pending:
            if col in pending:
                c, rem = pending[col]
                line.append(dict(c, spanned=True))
                if rem - 1 > 0:
                    pending[col] = (c, rem - 1)
                else:
                    del pending[col]
                col += 1
                continue
            c = cells.pop(0)
            for k in range(c['colspan']):
                line.append(dict(c, spanned=k > 0))
                if c['rowspan'] > 1:
                    pending[col] = (c, c['rowspan'] - 1)
                col += 1
        out.append({'attrs': r['attrs'], 'cells': line})
    return out


def num(s):
    s = s.strip().replace('%', '').replace('−', '-')
    s = s.split('(')[0].strip()
    if s in ('', '–', '—', '-', '?', 'N/A'):
        return None
    m = re.fullmatch(r'<?\s*(\d+)(?:[.,](\d+))?', s)
    if not m:
        return None
    return float(m.group(1) + ('.' + m.group(2) if m.group(2) else ''))


def sample(s):
    s = s.strip()
    if not s:
        return None
    m = re.match(r'([\d.,\s]+)', s)
    if not m:
        return None
    d = re.sub(r'[^\d]', '', m.group(1))
    return int(d) if d else None


def parse_date(s, year):
    """Turkish/English fieldwork strings -> (start, end, precision). year = table year of END."""
    import datetime as dt
    t = tr_lower(strip_markup(s)).replace('—', '-').replace('–', '-').replace('−', '-')
    t = t.replace('*', '').strip()
    t = re.sub(r'\s*-\s*', '-', t)
    toks = re.findall(r'\d+|[a-zçğıöşü]+|-', t)
    # month-only
    def mon(tok):
        return MONTHS.get(tok) or MONTHS.get(tok[:3])
    days, months, yrs, seq = [], [], [], []
    for tk in toks:
        if tk == '-':
            seq.append('-')
        elif tk.isdigit():
            v = int(tk)
            if v > 1900:
                seq.append(('Y', v))
            else:
                seq.append(('D', v))
        elif mon(tk):
            seq.append(('M', mon(tk)))
    # split into start / end by '-'
    if '-' in seq:
        i = seq.index('-')
        a, b = seq[:i], seq[i + 1:]
    else:
        a, b = [], seq
    def get(part, k):
        for x in part:
            if x != '-' and x[0] == k:
                return x[1]
        return None
    ed, em, ey = get(b, 'D'), get(b, 'M'), get(b, 'Y') or year
    sd, sm, sy = get(a, 'D'), get(a, 'M'), get(a, 'Y')
    if em is None:
        return None, None, 'unknown'
    if ed is None and not a:
        import calendar
        last = calendar.monthrange(ey, em)[1]
        return dt.date(ey, em, 1), dt.date(ey, em, last), 'month'
    if ed is None:
        ed = 28
    end = dt.date(ey, em, ed)
    if sd is None:
        return end, end, 'day'
    sm = sm or em
    sy = sy or (ey if sm <= em else ey - 1)
    try:
        start = dt.date(sy, sm, sd)
    except ValueError:
        start = end
    if start > end:
        start = end
    return start, end, 'day'
