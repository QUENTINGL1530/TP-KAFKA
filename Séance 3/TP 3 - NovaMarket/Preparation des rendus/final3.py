from pathlib import Path
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from zipfile import ZipFile,ZIP_DEFLATED
import re
proof=Path('docs/preuves')
log=lambda n:(proof/(n+'.txt')).read_text()
assert 'ROLLBACK' in log('M07') and 'nova_app' in log('M07')
assert log('M09').count('inséré')==3
assert log('M10a').count('inséré')==2
assert log('M10b').count('doublon ignoré')==7
assert 'Code de sortie = 86' in log('M10c') and log('M10c').count('offset=7')==2
assert 'Lignes SQL = 6' in log('M11') and re.search(r'^\s*6\s*$',log('reprise'),re.M)
q=Path('docs/S3.md').read_text().split('## Questions Q01–Q10')[-1]
blocks=[
('Versions et ports','M06 • macOS 26.5.2, OpenJDK 21, Kafka 4.4.0, Python 3.12.16, confluent-kafka 2.16.2, Psycopg 3.3.10 et PostgreSQL 19.0. Le projet reprend une copie du stockage Kafka de S2. Les captures VS Code montrent les contrôles et les sorties enregistrées pendant le TP.','M06'),
('Base et rôle','M07 • bash infra/init-local.sh démarre le cluster isolé. Dans bash infra/m07.sh, le compte administrateur crée novamarket et autorise nova_app à se connecter, lire et insérer. Après ROLLBACK, la ligne test-sql disparaît.','M07'),
('API et topic','M08 • Après source infra/env.sh, "$PY" -m novamarket.api lance le serveur HTTP. Les lots initial, suite et incident contiennent 3, 2 et 1 événements. La commande bash infra/m08.sh crée nova.orders et publie le premier lot.','M08'),
('Résultats des scénarios','M09 • Le script terminer.sh lance bash infra/scenarios.sh M09. Le groupe nova-s3 insère trois événements dans order_events. Sa position suivante vaut 3.','M09'),
('','M10a • Pendant l’arrêt du consommateur, je prévoyais trois lignes en base. Après publication de suite, le compteur reste à trois et le retard passe à deux. À la reprise, nova-s3 insère les deux lignes manquantes.','M10a'),
('','M10b • Le nouveau groupe nova-rejeu relit les cinq messages. La republication de suite produit ensuite deux nouveaux offsets, 5 et 6. Les sept tentatives retrouvent des event_id existants. La table conserve cinq lignes.','M10b'),
('','M10c • La commande "$PY" -m novamarket.consommateur --max 1 --crash-apres-sql evt-6 provoque la sortie 86. Après le commit SQL, la position du groupe reste à 7. À la reprise, le consommateur relit cet offset, ignore le doublon et valide la position 8.','M10c'),
('','M11 • Les huit publications correspondent à six événements distincts. Le groupe nova-s3 est à jour et evt-6 apparaît une seule fois en base. Après redémarrage par bash infra/reprise.sh, les six lignes sont toujours présentes.','M11'),
('Erreurs et corrections','La session initiale refusait la mémoire partagée puis la connexion par socket Unix. Le lancement local des scripts a permis à PostgreSQL de fonctionner sur 15432 sans interrompre le service sur 5432. Après un délai de lecture dépassé, le contrôle du journal Kafka a confirmé les trois envois. Le redémarrage local en IPv4 a permis de les consommer sans les republier.',None)]
d=Document();s=d.sections[0];s.page_height=Cm(29.7);s.page_width=Cm(21);s.left_margin=s.right_margin=Cm(1.7);s.top_margin=s.bottom_margin=Cm(1.6)
n=d.styles['Normal'];n.font.name='Calibri';n.font.size=Pt(11);n.paragraph_format.space_after=Pt(6);n.paragraph_format.line_spacing=1.05
md=[]
def add(t,size=0,pre=''):
 md.append(pre+t)
 r=d.add_paragraph().add_run(t)
 if size:r.bold=True;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string('164662')
add('NovaMarket • Ingestion de commandes',20,'# ')
add('Quentin Guillaume   ·   Séance 3   ·   14 décembre 2026')
for i,(title,body,img) in enumerate(blocks):
 if i in (3,6):d.add_page_break()
 if title:add(title,14,'## ')
 add(body)
 if img:
  path=proof/(img+'.jpg')
  d.add_picture(str(path),width=Cm(17.5))
  md.append('!['+img+'](preuves/'+img+'.jpg)')
d.add_page_break();add('Questions Q01–Q10',17,'## ')
for l in q.strip().splitlines():
 if l.strip():add(l,11.5 if re.match('Q[01]',l) else 0)
Path('docs/S3.md').write_text('\n\n'.join(md)+'\n')
d.core_properties.author='Quentin Guillaume'
o='../outputs/TP3_NovaMarket_Quentin_Guillaume.docx';d.save(o);assert len(Document(o).inline_shapes)==8
with ZipFile('../outputs/TP3_NovaMarket.zip','w',ZIP_DEFLATED) as z:
 for folder in ['infra','novamarket','docs']:
  for f in Path(folder).rglob('*'):
   if f.is_file() and f.suffix!='.pyc' and f.stat().st_size:z.write(f)
 for f in ['README.md','requirements.txt','.gitignore','terminer.sh']:z.write(f)
