from docx import Document
from docx.shared import Cm,Pt,RGBColor
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
md=Path('docs/S3.md')
t=md.read_text().replace('## Résultats des scénarios','Le contrôle des routes initial, suite et incident a retourné respectivement 3, 2 et 1 événements. Après redémarrage, kafka-dump-log.sh --print-data-log a confirmé la présence de evt-1 à evt-3 aux offsets 0 à 2 sur disque.\n\n## Résultats des scénarios').replace('Le démarrage local de PostgreSQL reste nécessaire.','Le démarrage local de PostgreSQL reste nécessaire. La lecture par kafka-console-consumer.sh a expiré. Le contrôle sur disque confirme les écritures, mais la consommation réseau reste à vérifier.')
md.write_text(t)
d=Document();s=d.sections[0];s.page_height=Cm(29.7);s.page_width=Cm(21);s.left_margin=s.right_margin=Cm(1.8);s.top_margin=s.bottom_margin=Cm(1.7)
n=d.styles['Normal'];n.font.name='Calibri';n.font.size=Pt(11);n.paragraph_format.space_after=Pt(6);n.paragraph_format.line_spacing=1.07
for l in t.splitlines():
 if not l:continue
 if '## Résultats' in l or '## Questions' in l:d.add_page_break()
 if l.startswith('!'):d.add_picture('docs/'+l.split('(')[1][:-1],width=Cm(17.3));continue
 if l.startswith('#') or l.startswith('Q0') or l.startswith('Q10'):
  r=d.add_paragraph().add_run(l.lstrip('# '));r.bold=True;r.font.size=Pt(21 if l.startswith('# ') else 14 if l.startswith('#') else 11);r.font.color.rgb=RGBColor.from_string('164662')
 else:d.add_paragraph(l)
d.core_properties.author='Quentin Guillaume'
o='../outputs/S3_NovaMarket_Quentin_Guillaume.docx';d.save(o);assert len(Document(o).inline_shapes)==2
with ZipFile('../outputs/S3_NovaMarket.zip','w',ZIP_DEFLATED) as z:
 for folder in ['infra','novamarket','docs']:
  for f in Path(folder).rglob('*'):
   if f.is_file() and f.suffix!='.pyc' and f.stat().st_size:z.write(f)
 for f in ['README.md','requirements.txt','.gitignore']:z.write(f)
