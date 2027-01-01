"""Compare Mike's stable sheet (xlsx export) with the horse lists in digest_prompt.txt.
Usage: python3 -I tools/check_barn.py stable.xlsx
NAMED   = an unnamed handle whose sheet row now has a name -> run tools/name_horse.py
ADDED / GONE / SYNDICATE = other differences: report only."""
import openpyxl, re, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'digest_prompt.txt'
s = P.read_text(encoding='utf-8')
i = s.index("  'ulysses rose':'Eclipse'")
master = {a or b: c for a, b, c in re.findall(r"(?:'([^'\n]+)'|\"([^\"\n]+)\")\s*:\s*'([^']+)'", s[i:s.index('\n}', i)])}
# dam -> handle, including alternative spellings that are in the badge map
handles = {re.sub(r" '25 (colt|filly)$", '', k): k for k in master if re.search(r" '25 (colt|filly)$", k)}
SYN = {'CMWLTH': 'Commonwealth', 'Middleham': 'Middleham Park', 'Bradley TB': 'Bradley Thoroughbreds'}
ws = openpyxl.load_workbook(sys.argv[1], data_only=True)['Stable']
n = diffs = 0; end = False; names = set(); dams = set()
for r in range(3, ws.max_row + 1):
    nm, sex, syn, _, bl = [str(ws.cell(r, c).value or '').strip() for c in range(1, 6)]
    if nm.startswith('***'): end = True; break
    if not (nm or syn): continue
    n += 1; syn = SYN.get(syn, syn)
    key = re.sub(r'\s*\([A-Za-z]{2,4}\)', '', nm).lower().strip()
    parts = re.split(r'\s+(?:&|[xX×])\s+', bl, maxsplit=1)
    dam = re.sub(r'\(.*', '', parts[1]).strip().lower() if len(parts) > 1 else ''
    if key in ('unamed', 'unnamed', 'tbd', ''):
        dams.add(dam)
        if dam not in handles: diffs += 1; print(f'ADDED row {r}: unnamed {sex} by {bl} ({syn})')
        continue
    names.add(key)
    if key not in master:
        diffs += 1
        if dam in handles: print(f'NAMED row {r}: "{handles[dam]}" is now "{nm}" ({bl}; {syn})')
        else: print(f'ADDED row {r}: {nm} ({sex}; {bl}; {syn})')
    elif master[key] != syn: diffs += 1; print(f'SYNDICATE row {r}: {nm} sheet={syn} digest={master[key]}')
if not end or n < 40: sys.exit(f'READ_FAILED: only {n} rows / end marker found={end}. Do not act on this.')
for k in master:
    if not re.search(r" '25 (colt|filly)$", k) and k not in names: diffs += 1; print('GONE: in the digest but not active in the sheet:', k)
print(f'CHECKED {n} active rows, {diffs} differences')
