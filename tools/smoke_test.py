"""Offline test: runs the digest validator, generator and verifier on sample data.
Overwrites /tmp/digest_* files; never run it during a real digest run."""
import re,subprocess,json,sys,os,pathlib
s=open(pathlib.Path(__file__).resolve().parent.parent/'digest_prompt.txt',encoding='utf-8').read()
def block(start,tag):
    i=s.index(start); j=s.index('\n',i)+1; k=s.index('\n'+tag+'\n',j); return s[j:k]
# CSS
m=[x for x in re.finditer(r"```bash\n(.*?)\n```",s,re.S) if 'digest_css.txt' in x.group(1) and ('cat >' in x.group(1) or "'w'" in x.group(1))]
print('css blocks',len(m)); subprocess.run(['bash','-c',m[0].group(1)])
val=block("python3 << 'VALEOF'",'VALEOF')
gi=s.index('## STEP 7.5'); g0=s.index("python3 << 'PYEOF'",gi); gen=s[s.index('\n',g0)+1:s.index('\nPYEOF\n',g0)]
v6=block("python3 << 'S76EOF'",'S76EOF')
H=re.findall(r"^   ([A-Z][^-→]+?) - ([A-Z][^→]+?) → ([A-Z].{1,30})$",s,re.M); H+=[('Arabian Lion','Blinkers','Blink Of An Eye'),('Annapolis','Saucily',"Saucily '25 Colt"),('King of Change','Voice','Oracle of Delphi')]; SY={'Blink Of An Eye':'Wasabi',"Saucily '25 Colt":'Wasabi','Oracle of Delphi':'Team Valor'}; print('horses',len(H))
subj="Woodford Racing ALUMNI HALL - December 1, 2026 Update"; snd='benhaggin@woodfordracing.ccsend.com'
q="He started under tack with the November group and is galloping."
def data(n):
    u=[{"horse":h,"syndicate":SY.get(h,"Woodford"),"text":"The "+a+" has been on the track at Eisaman's since November 19, is now galloping, and is called a great mover with a great body.","source":{"sender":snd,"subject":subj,"date":"2026-12-29","quote":q}} for a,b,h in H[:n]]
    json.dump({"version":"4e.1","evidence":[{"horse":x["horse"],"syndicate":"Woodford","sender":snd,"subject":subj,"date":"2026-12-29","quote":q,"is_mpr_entry":False,"is_self_declared":False} for x in u],"summary":{}},open('/tmp/step_4e_evidence.json','w'))
    r=[{"grade":"G1","race_name":"Test Stakes","dist_surface":"1m · Dirt","winner":"Test Horse","track":"Santa Anita","country":"USA","date_short":"Sat\nJan 2"}]
    json.dump({"today_display":"Saturday, January 2, 2027","yesterday_display":"Friday, January 1, 2027","my_stable":{"entries":[],"results":[],"works":[{"horse":"McCoy","syndicate":"Woodford","text":"Dec 30 · Fair Grounds · 4F · :49.00 Breezing"}]},"stable_updates":u,"top10":[{"headline":"Story %d"%i,"text":"Some summary text."} for i in range(10)],
     "stakes_recap":{"usa":[{"track":"Santa Anita","country":"USA","date_display":"Friday, January 1, 2027","races":r}],"europe":[]},
     "upcoming":[{"day_label":"YESTERDAY — Fri Jan 1","races":r},{"day_label":"TODAY — Sat Jan 2","races":r},{"day_label":"TOMORROW — Sun Jan 3","races":r}],
     "sales_industry":[{"headline":"A","text":"b"},{"headline":"C","text":"d"}]},open('/tmp/digest_data.json','w'))
open('/tmp/step_5drf_done.txt','w').write('fwdeq_searched=YES')
sz={}
fails=0
for n in (0,len(H)):
    data(n)
    for nm,c in (('VALIDATE',val),('GENERATE',gen),('VERIFY',v6)):
        r=subprocess.run([sys.executable,'-'],input=c,text=True,capture_output=True,cwd='/tmp')
        fails+=r.returncode!=0; print('==',n,nm,'exit',r.returncode); print('\n'.join((r.stdout+r.stderr).splitlines()[-22:]) if n else r.stderr[-800:])
    if os.path.exists('/tmp/digest_draft.html'):
        h=open('/tmp/digest_draft.html',encoding='utf-8').read(); sz[n]=len(h.encode()); print('bytes',sz[n],'handles rendered',sum(h.lower().count(x[2].lower().replace("'","'"))>0 for x in H),'gray badges','UNKNOWN' in h)
print(sz)
ok=not fails and all(x[2].lower() in h.lower() for x in H) and sz[len(H)]<100000
print('SMOKE PASS' if ok else 'SMOKE FAIL'); sys.exit(not ok)
