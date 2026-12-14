# NovaMarket S3 sur macOS
Depuis le dossier s3, charger source infra/env.sh dans chaque terminal. Le projet utilise le JDK 21 Homebrew et PostgreSQL 19 dans /Library/PostgreSQL/19/bin. Les mots de passe et les données locales sont exclus de l’archive.

Pour une nouvelle extraction sur ce Mac, exécuter bash infra/preparer.sh une seule fois. Cette étape utilise les binaires Kafka du projet S2 et initialise un stockage neuf. Ne pas exécuter cette préparation dans la copie déjà utilisée.

1. T1 — source infra/env.sh puis "$K/kafka-server-start.sh" .runtime/kafka.properties
2. T2 — bash infra/init-local.sh puis bash infra/m07.sh (création du rôle et de la table une seule fois).
3. T4 — source infra/env.sh puis "$PY" -m novamarket.api
4. T2 — bash infra/m08.sh uniquement si le topic est absent. Le premier lot a déjà été publié dans la copie de travail.
5. T3 — lancer successivement bash infra/scenarios.sh M09 puis remplacer M09 par M10a, M10b, M10c et M11. Attendre la fin de chaque étape. Ne pas relancer une publication déjà effectuée.
6. Arrêter l’API avec Ctrl+C dans T4. Lancer bash infra/reprise.sh pour vérifier la persistance et arrêter le cluster local. Arrêter Kafka avec Ctrl+C dans T1.
