## Réponses Q01 à Q10

**Q01 — Quel système exécute Kafka ?**  
La commande `uname -sm` renvoie `Darwin arm64` et `sw_vers` indique macOS 26.5.2. Kafka tourne directement sur le Mac, hors Ubuntu et WSL2.

**Q02 — Pourquoi ces ports ?**  
Avant le démarrage, `lsof -nP -iTCP:9092 -sTCP:LISTEN` et le même test sur 9093 n’ont trouvé aucun service. J’ai donc conservé 9092 pour les clients et 9093 pour le contrôleur.

**Q03 — Comment les terminaux partagent-ils les paramètres ?**  
Le fichier `infra/ports.env` centralise les ports. La commande `source infra/env.sh` exporte les paramètres et définit les chemins de Kafka et de Python. Chaque terminal possède son propre environnement et doit donc charger ce fichier.

**Q04 — Quelles sont les étapes de l’installation ?**  
Le téléchargement fournit les programmes Kafka dont l’intégrité est vérifiée par SHA-512. Le rendu crée la configuration propre à la machine avec les ports et le chemin de stockage. Le formatage initial inscrit les métadonnées du cluster sur disque et ne doit pas être répété au redémarrage.

**Q05 — Qui fait quoi dans le nœud 1 ?**  
Le broker reçoit les événements, les conserve et les sert aux consommateurs sur 9092. Le contrôleur KRaft gère les métadonnées du cluster et les élections de leaders. Ici, le processus Java de PID 66145 assurait ces deux rôles au premier démarrage.

**Q06 — Les messages sont-ils répartis automatiquement sur des partitions distinctes ?**  
Non. Les deux messages sans clé du terminal ont rejoint la partition 0, aux offsets 0 et 1. Le producteur peut regrouper plusieurs envois sans clé sur une même partition.

**Q07 — Pourquoi peut-on relire les messages ?**  
La lecture parcourt le journal sans effacer les événements. La configuration fixe la rétention à 168 heures et la suppression s’effectue par segments. Un nouveau groupe peut donc relire les données encore présentes.

**Q08 — La prévision est-elle vérifiée ?**  
Je prévoyais 5 messages pour A, puis 0 pour A et 5 pour B. Les trois lignes TOTAL confirment cette prévision, avec deux messages du terminal et trois de Python.

**Q09 — Pourquoi 5, 0, 5 ?**  
Chaque `group.id` a sa propre progression par partition. Après chaque lecture, A valide la position suivante par un commit synchrone et son deuxième passage démarre à la fin du journal. B ne possède encore aucun offset valide, donc `auto.offset.reset=earliest` le fait démarrer au premier événement disponible.

**Q10 — Qu’a conservé Kafka ?**  
Avant et après redémarrage, terminal-1 se trouve en partition 0 à l’offset 0 et terminal-2 en partition 0 à l’offset 1. Les données ont persisté sur disque. Un seul broker avec une seule réplique laisse toutefois le service indisponible pendant l’arrêt.

## Questions complémentaires

1. **Exécution.** Le broker est un processus Java hébergé par la machine. Le topic est le journal logique dans lequel ce processus organise les événements.
2. **Ports.** Le port 9093 sert aux échanges de contrôle KRaft. Les clients utilisent l’adresse annoncée sur 9092.
3. **Offsets.** Un offset est local à une partition. Dans s2.demo, terminal-1, alpha et gamma ont chacun l’offset 0 dans les partitions 0, 1 et 2 respectivement.
4. **Indépendance.** A et B lisent le même journal. Les validations de A ne modifient aucune position de B.
5. **Consommateur arrêté.** Si personne ne prend sa relève, les nouveaux événements s’accumulent et le retard du groupe augmente. À la reprise, il repart de sa position validée si elle reste disponible, sinon la stratégie de réinitialisation s’applique.
6. **Limites pour PostgreSQL.** Kafka conserve ici les événements et leur ordre par partition. L’idempotence du producteur limite les doublons lors des nouvelles tentatives d’envoi. Une écriture SQL suivie d’une panne avant le commit Kafka pourrait être rejouée, d’où l’intérêt d’une clé unique côté base en S3.
