"""Give an unnamed prospect its registered name everywhere in digest_prompt.txt.
Usage: python3 tools/name_horse.py "Mannhall '25 Colt" "New Name" """
import json, re, sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'digest_prompt.txt'
handle, name = sys.argv[1].strip(), sys.argv[2].strip()
if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 .'&-]{1,24}", name): sys.exit('BAD_NAME: ' + name)
s = P.read_text(encoding='utf-8')
# accept any alternative dam spelling listed in the prompt
dam, _, tail = handle.partition(" '25 ")
groups = [[w.strip() for w in g.split('=')] for g in re.search(r"Other spellings of the same dams: (.+?)\.\n", s).group(1).split(';')]
for g in groups + [['Marie Lee', 'Maria Lee']]:
    if dam.lower() in [w.lower() for w in g]: handle = g[0] + " '25 " + tail
m = re.search(r"^(" + re.escape(handle) + r")(\s*)→ (.+?)(\s{2,}.*)?$", s, re.M | re.I)
if not m: sys.exit('NO_SUCH_HANDLE: ' + handle)
handle, syn = m.group(1), m.group(3).strip()
if re.search(r"^" + re.escape(name) + r"\s*→", s, re.M | re.I): sys.exit('ALREADY_PRESENT: ' + name)
if re.search(r'(?<!un)named ', m.group(4) or '', re.I): sys.exit('ALREADY_NAMED: ' + m.group(0))
def sub(pat, new, what):
    global s
    s, k = re.subn(pat, lambda _: new, s, count=1, flags=re.M)
    if k != 1: sys.exit('EDIT_FAILED: ' + what)
sub(re.escape(m.group(0)), f'{handle}{m.group(2)}→ {syn}   (now named — use "{name}")\n{name:<22}→ {syn}', 'master table')
sub(r"^\| " + re.escape(handle) + r"\s*\|", f"| {name} ({handle} — now named) |", 'prospects table')
q = json.dumps(name.lower())
sub(r"MASTER = \{'ulysses rose',", "MASTER = {'ulysses rose'," + q + ",", 'validator')
sub(r"  'ulysses rose':'Eclipse',", "  'ulysses rose':'Eclipse'," + q + ":'" + syn + "',", 'badge map')
s = re.sub(r"(?m)^(   .+ → )" + re.escape(handle) + "$", lambda x: x.group(1) + name, s)   # Step 4e matching list, if present
P.write_text(s, encoding='utf-8'); print(f'NAMED: {handle} -> {name} ({syn})')
