from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
import re
root=Path.home()/'Projects/m1-ingestion'
read=lambda f:(root/f).read_text().strip()
s=read('docs/S2.md').replace('`','')
d=Document();sec=d.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=Cm(2);sec.top_margin=sec.bottom_margin=Cm(2)
navy='15334E';teal='00766E'
n=d.styles['Normal'];n.font.name='Calibri';n.font.size=Pt(11);n.font.color.rgb=RGBColor.from_string(navy);n.paragraph_format.space_after=Pt(6);n.paragraph_format.line_spacing=1.09
def run(p,t,size,color,b=True):
 r=p.add_run(t);r.bold=b;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color);return r
run(sec.header.paragraphs[0],'YNOV NANTES     /     M1                                      COLLECTE ET INGESTION DE DONNÉES     •     S2',9,teal)
f=sec.footer.paragraphs[0];run(f,'QUENTIN GUILLAUME      /      14 DÉCEMBRE 2026                                                KAFKA     /     ',9,navy)
a=OxmlElement('w:fldSimple');a.set(qn('w:instr'),'PAGE');f._p.append(a)
p=d.add_paragraph
def h(t):run(p(),t,13,teal)
def page(t):
 d.add_page_break();run(p(),t,22,navy)
def code(t):
 q=p();q.paragraph_format.line_spacing=1.02;r=run(q,t,8.5,navy,False);r.font.name='Courier New';bg=OxmlElement('w:shd');bg.set(qn('w:fill'),'EDF4F7');q._p.get_or_add_pPr().append(bg)
def pic(i):
 d.add_picture(str(root/f'docs/preuves/{i:02}.png'),width=Cm(16.8))
def table(rows):
 t=d.add_table(rows=0,cols=len(rows[0]))
 for i,row in enumerate(rows):
  for c,v in zip(t.add_row().cells,row):
   bg=OxmlElement('w:shd');bg.set(qn('w:fill'),navy if not i else ('EAF3F5' if i%2 else 'F5F8FA'));c._tc.get_or_add_tcPr().append(bg)
   q=c.paragraphs[0];q.paragraph_format.space_before=Pt(4);run(q,v,10,'FFFFFF' if not i else navy,not i)
 p()
run(p(),'Apache Kafka en mode KRaft',26,navy)
h('Compte rendu de TP  •  Quentin Guillaume  •  14 décembre 2026')
p('Le TP suit cinq événements depuis leur publication dans le topic s2.demo jusqu’à leur relecture après redémarrage. Il permet de distinguer la position d’un événement dans le journal de la progression de chaque groupe de consommateurs.')
table([['Test','Résultat observé','Interprétation'],['Publication','2 messages en console et 3 en Python','Les 5 événements occupent 3 partitions.'],['Lectures A, A puis B','5, puis 0, puis 5','Chaque groupe conserve sa propre progression.'],['Redémarrage','5 événements retrouvés','Les partitions et les offsets sont inchangés.']])
h('Environnement de travail')
p(s.split('## Configuration et versions\n\n')[1].split('\n')[0])
table([[v.strip() for v in l.strip('|').split('|')] for l in s.splitlines() if l.startswith('|') and '---' not in l])
h('Organisation du projet')
p('Le dossier infra contient les paramètres et le modèle de configuration. Les clients Python se trouvent dans examples. Le dossier .runtime regroupe Kafka, les journaux et les données persistantes. Les captures reproduisent les sorties enregistrées dans docs/preuves.')
page('01    Préparer le nœud Kafka')
h('M00 et M01   /   Prérequis et choix des ports')
p('Les cinq ports testés étaient disponibles avant le démarrage. Le chargement de infra/env.sh sélectionne OpenJDK 21 pour le TP et laisse Java 12 comme version par défaut du système.')
pic(1)
h('M02   /   Configuration et initialisation du stockage')
p('La somme SHA-512 confirme l’intégrité de l’archive. Le script de rendu remplace les marqueurs du modèle par les deux ports et le chemin absolu du projet.')
code('cd ~/Projects/m1-ingestion\nsource infra/env.sh\npython3.12 infra/render-kafka.py')
pic(2)
p('Le formatage initial associe le stockage à l’identifiant du cluster. Pour une reprise, il faut conserver .runtime/kafka-data et démarrer directement le serveur avec la configuration existante.')
page('02    Publier cinq événements')
h('M03   /   État du cluster et création du topic')
p('Le processus Java 66145 écoute sur les deux ports locaux. Le contrôleur élu porte l’identifiant 1. Le nœud 1 est aussi leader des trois partitions de s2.demo et héberge leur unique réplique.')
pic(3)
h('M04   /   Envois depuis le terminal et Python')
p('La console publie deux messages sans clé. Le producteur Python utilise ensuite les libellés alpha, beta et gamma comme clés. Les trois confirmations indiquent la partition et l’offset attribués par Kafka.')
pic(4)
table([['Partition','Offset 0','Offset 1'],['0','terminal-1','terminal-2'],['1','alpha','beta'],['2','gamma','Aucun événement']])
page('03    Comparer les consommateurs')
h('M04   /   Trois lectures successives')
p('Au premier passage, le groupe A lit les cinq événements et valide sa progression. Aucun nouvel événement n’arrive avant son deuxième passage. Le groupe B commence ensuite sa propre lecture au début du journal.')
pic(5)
h('M05   /   Positions validées du groupe A')
pic(6)
p('Le retard se calcule en soustrayant la position validée de la position de fin de journal. Sur les partitions 0 et 1, le calcul donne 2 − 2 = 0. Sur la partition 2, il donne 1 − 1 = 0.')
p('La partition 2 contient uniquement gamma à l’offset 0. La position validée vaut donc 1, qui correspond au prochain événement à lire. Le groupe A est à jour sur les trois partitions.')
page('04    Vérifier la reprise')
h('M05   /   Arrêt et redémarrage du même nœud')
p('Les journaux serveur indiquent un premier démarrage à 13 h 14 min 25 s et un second à 13 h 15 min 40 s. Après la reprise, une lecture depuis le début retrouve les cinq événements.')
pic(7)
table([['Événement','Avant • partition / offset','Après • partition / offset']]+[[v,k,k] for v,k in zip(['terminal-1','terminal-2','alpha','beta','gamma'],['0 / 0','0 / 1','1 / 0','1 / 1','2 / 0'])])
h('Ordre de lecture et persistance')
p('Le groupe A avait lu gamma en premier. Après redémarrage, la console affiche alpha en premier. Kafka garantit l’ordre à l’intérieur de chaque partition. Les événements de partitions différentes peuvent donc apparaître dans un autre ordre sans que leur position ait changé.')
h('Incident lors du contrôle de l’arrêt')
p('Un premier contrôle a été effectué trop tôt. La commande wait, exécutée dans un pipeline, a signalé « pid 66145 is not a child of this shell ». Le journal serveur et la relecture permettent de vérifier la reprise. Le contrôle final confirme que les ports 9092 et 9093 sont libres.')
h('Limite de l’expérience')
p('Le test confirme la persistance sur le disque local après un arrêt contrôlé. Avec une seule réplique, une perte du disque laisserait le cluster sans autre copie des événements.')
qs=re.findall(r'\*\*(Q\d+.*?)\*\*\s*(.*)',s)
assert len(qs)==10
for i in [0,5]:
 page('Questions de compréhension  •  '+('1 à 5' if not i else '6 à 10'))
 for title,body in qs[i:i+5]:h(title);p(body)
page('Analyse complémentaire')
for t,b in re.findall(r'\d\. \*\*(.*?)\*\* (.*)',s):h(t.rstrip('.'));p(b)
h('Préparer la séance 3')
p('Conserver .venv, .runtime/kafka-data, les paramètres, les scripts et les preuves. Pour identifier un événement dans PostgreSQL, une contrainte unique sur le triplet (topic, partition, offset) permettrait de reconnaître une relecture du même enregistrement dans ce topic.')
page('Annexe A    Reprendre le TP sur Mac')
for l in read('README.md').split('## ')[1:]:
 title,cmd,after=l.strip().split('```');h(title.strip());code(cmd[5:].strip())
 if after.strip():p(after.strip().replace('`',''))
h('Sélection du JDK et des ports')
for f in ['infra/ports.env','infra/env.sh']:h(f);code(read(f))
page('Annexe B    Configuration du serveur')
for f in ['infra/kafka.properties.in','infra/render-kafka.py']:h(f);code(read(f))
h('Dépendance Python')
code(read('requirements.txt'))
p('Le paramètre auto.create.topics.enable=false impose la création explicite du topic. Le facteur de réplication de 1 permet au nœud unique de stocker les offsets des groupes.')
for name,desc in [('producer','Le producteur sérialise chaque message en JSON. La fonction de rappel signale la livraison ou l’échec. La méthode flush attend les confirmations avant la fin du programme.'),('consumer','Le consommateur décode chaque message et valide sa progression après traitement. La durée maximale de lecture permet au deuxième passage de se terminer même sans nouvel événement.')]:
 page('Annexe '+('C    Producteur' if name=='producer' else 'D    Consommateur')+' Python');p(desc);f='examples/'+name+'.py';h(f);code(read(f))
out='outputs/TP_S2_Kafka_Quentin_Guillaume.docx';d.core_properties.author='Quentin Guillaume';d.save(out);print(len(Document(out).inline_shapes),Path(out).stat().st_size)
