# Reprendre le TP sur ce Mac

Le projet installé est dans `~/Projects/m1-ingestion`. Ouvrir ce dossier dans VS Code et choisir `.venv/bin/python` comme interpréteur. Les données restent sur ce Mac. Le ZIP contient le code et les preuves.

## T1 — Démarrer le serveur existant

```bash
cd ~/Projects/m1-ingestion
source infra/env.sh
"$K/kafka-server-start.sh" .runtime/kafka.properties
```

Attendre « Kafka Server started ». Ne pas reformater le stockage.

## T2 — Vérifier l’état du cluster

```bash
cd ~/Projects/m1-ingestion
source infra/env.sh
"$K/kafka-metadata-quorum.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" describe --status
"$K/kafka-topics.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" --describe --topic s2.demo
"$K/kafka-consumer-groups.sh" --bootstrap-server "$KAFKA_BOOTSTRAP" --describe --group s2-groupe-a
```

## T3 — Refaire la comparaison sans ajouter de messages

```bash
cd ~/Projects/m1-ingestion
source infra/env.sh
source .venv/bin/activate
essai=$(date +%s)
for groupe in a a b; do
  GROUP_ID="revision-$essai-$groupe" "$PY" -m examples.consumer
done
```

Compter 20 secondes par lecture. Avec les cinq événements encore disponibles, on retrouve 5 → 0 → 5. Relancer le producteur ajouterait trois événements. Pour arrêter Kafka, utiliser Ctrl+C dans T1 puis vérifier dans T2 avec `lsof -nP -iTCP:9092 -iTCP:9093 -sTCP:LISTEN`.
