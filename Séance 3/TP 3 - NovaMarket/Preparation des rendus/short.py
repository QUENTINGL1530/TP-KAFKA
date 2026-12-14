from docx import Document
from docx.shared import Cm,Pt,RGBColor
from pathlib import Path
import re
d=Document();s=d.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(1.7);s.top_margin=s.bottom_margin=Cm(1.65)
n=d.styles['Normal'];n.font.name='Calibri';n.font.size=Pt(11);n.paragraph_format.space_after=Pt(6);n.paragraph_format.line_spacing=1.05
p=d.add_paragraph
def h(t,size=13):
 r=p().add_run(t);r.bold=True;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string('164662')
h('S2 — Journal de réalisation Kafka',20)
p('Quentin Guillaume   ·   Ynov Nantes   ·   14 décembre 2026')
h('Configuration et versions')
p('macOS 26.5.2 (arm64)  ·  OpenJDK 21.0.13.1  ·  Kafka 4.4.0 en mode KRaft\nPython 3.12.16  ·  confluent-kafka 2.16.2  ·  Installation native sans Docker')
p('Sur 127.0.0.1, le port 9092 accueille les clients Kafka et le port 9093 le contrôleur. Les ports 15432 et 8000 sont prévus pour PostgreSQL et l’API en séance 3.')
h('Observations et preuves')
p('Le nœud 1 est leader des trois partitions de s2.demo. Chaque partition possède une seule réplique. Les captures montrent les sorties du TP relues dans le terminal intégré de VS Code.')
for i in (14,15,16):d.add_picture(f'work/vs{i}.jpg',width=Cm(17.5))
p('La partition 2 contient uniquement gamma, contre deux événements dans chacune des autres partitions. Sa prochaine position est donc 1 au lieu de 2. Le retard du groupe A est nul partout.')
d.add_page_break();h('Réponses aux questions Q01 à Q10',17)
a=(Path.home()/'Projects/m1-ingestion/docs/S2.md').read_text().replace(chr(96),'')
qs=re.findall(r'\*\*(Q\d+).*?\*\*\s*(.*)',a)
for (q,b),t in zip(qs,['Système utilisé','Choix des ports','Variables d’environnement','Installation et stockage','Broker et contrôleur KRaft','Répartition des messages','Relecture','Prévision et résultats','Progression des groupes','Redémarrage']):
 if q=='Q06':b='Les deux messages du terminal occupent la partition 0, aux offsets 0 et 1. Sans clé, le producteur peut regrouper plusieurs envois sur une même partition.'
 if q=='Q10':b='Avant et après redémarrage, terminal-1 et terminal-2 occupent la partition 0 aux offsets 0 et 1. Ce test confirme la persistance locale après un arrêt contrôlé. Avec une seule réplique, il ne démontre ni la haute disponibilité ni la résistance à la perte du disque.'
 h(q+'    '+t,11.5);p(b)
d.core_properties.author='Quentin Guillaume'
o='outputs/S2_Kafka_Quentin_Guillaume.docx';d.save(o);assert len(qs)==10 and len(Document(o).inline_shapes)==3
