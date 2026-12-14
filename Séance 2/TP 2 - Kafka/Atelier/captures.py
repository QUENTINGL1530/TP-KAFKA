from pathlib import Path
import subprocess,html,tempfile
d=Path('docs/preuves').resolve()
titles=['Environnement et ports','Initialisation du stockage KRaft','Statut KRaft et description de s2.demo','Lecture console et envois Python','Lectures successives des groupes A, A et B','Offsets validés par le groupe A','Relecture après redémarrage']
with tempfile.TemporaryDirectory() as tmp:
 for i,title in enumerate(titles,1):
  f=d/f'{i:02}.txt'
  if not f.exists(): continue
  page=Path(tmp)/'preuve.html'
  page.write_text(f"""<!doctype html><meta charset=utf-8><style>body{{margin:44px;background:#102131;color:white;font:22px Helvetica}}small{{color:#68dfc6}}pre{{font:17px/1.55 Menlo;white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4;color:#e5edf6}}</style><small>KAFKA 4.4.0 &nbsp; / &nbsp; S2 &nbsp; / &nbsp; SORTIE ENREGISTRÉE · {f.name}</small><h2>{title}</h2><pre>{html.escape(f.read_text())}</pre>""")
  subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-background-networking','--no-first-run','--user-data-dir='+tmp+'/profile','--screenshot='+str(f.with_suffix('.png')),f'--window-size=1520,{[0,570,460,840,420,710,460,410][i]}',page.as_uri()],check=True,timeout=20)
