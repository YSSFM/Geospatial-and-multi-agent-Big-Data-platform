# Plateforme Big Data géospatiale et multi-agents
## Inégalités territoriales d'accès aux soins : région Fès-Meknès (Maroc)

Projet du module **Big Data avancé et bases de données NoSQL** (2026-2027).

## 1. Objectif

Surveiller, prédire et expliquer les inégalités d'accès aux soins de santé dans la région Fès-Meknès :

- intégrer des données sanitaires et géospatiales ouvertes ;
- calculer des indicateurs d'accessibilité par commune (distance, densité, score 2SFCA) ;
- prédire les zones sous-dotées avec un modèle MLlib ;
- afficher cartes et indicateurs dans Superset ;
- expliquer les résultats en français grâce à des agents IA (LangGraph + Ollama).

## 2. Architecture

```
Sources → NiFi → Kafka → Spark Streaming → HDFS + Iceberg (bronze / silver / gold)
                                               ↓
                         Spark + Sedona + MLlib (indicateurs, prédictions)
                                               ↓
                     Trino → Superset (cartes)   +   Agents LangGraph / Ollama
                                  Airflow orchestre l'ensemble
```

| Outil | Rôle |
|---|---|
| NiFi | Récupération et acheminement des données |
| Kafka | Flux d'événements (simulés) |
| HDFS + Iceberg | Stockage et tables versionnées |
| Spark Structured Streaming | Lecture de Kafka, écriture dans Iceberg |
| Sedona | Calculs spatiaux |
| MLlib | Modèles de prédiction |
| Trino | Requêtes SQL |
| Superset | Cartes et tableaux de bord |
| Airflow | Planification |
| Ollama + LangGraph | Agents d'explication |

## 3. Structure du dépôt

```
docker/       configuration Docker Compose (par profils)
ingestion/    générateur de flux, flux NiFi, scripts Kafka
spark/        jobs Spark, Sedona, tables Iceberg
ml/           notebooks et scripts MLlib
agents/       agents LangGraph / Ollama
dashboards/   exports Superset, requêtes Trino
data/         données d'exemple (les gros fichiers ne sont PAS versionnés)
rapport/      textes, captures, figures du rapport
mesures.md    toutes les mesures réelles (date, machine, commande)
```

## 4. Données

| Donnée | Source | Licence / remarque |
|---|---|---|
| Établissements de santé | OpenStreetMap, data.gov.ma | À compléter |
| Population par commune | HCP | À compléter |
| Limites administratives | GADM / HDX | À compléter |
| Routes | OpenStreetMap | ODbL : attribution obligatoire |
| Flux d'activité | **Simulé** (script Python) | Données fictives |

Aucune donnée personnelle n'est utilisée. Procédure de téléchargement : voir `data/README.md` (à compléter).

## 5. Versions utilisées

À remplir dès la phase 1 (elles doivent être compatibles entre elles) :

| Outil | Version |
|---|---|
| Spark | |
| Iceberg | |
| Sedona | |
| Kafka | |
| Trino | |
| Superset | |
| Airflow | |
| Ollama (modèle) | |

## 6. Démarrage rapide

À compléter au fil du projet :

```bash
git clone <URL_DU_DEPOT>
cd <NOM_DU_DEPOT>
# 1. lancer l'infrastructure
# 2. charger les données
# 3. lancer les traitements
# 4. ouvrir Superset
```

## 7. Équipe et rôles

| Membre | Rôle | Suppléant |
|---|---|---|
| (nom) | 1. Infrastructure et ingestion | rôle 2 |
| (nom) | 2. Traitement des données | rôle 1 |
| Youssouf | 3. Machine Learning | rôle 4 |
| (nom) | 4. Restitution et agents | rôle 3 |

## 8. Règles de travail

- une branche par membre (`feature/nom-tache`), fusion vers `main` après relecture ;
- messages de commit clairs ;
- aucun mot de passe ni fichier `.env` dans le dépôt ;
- aucune métrique inventée : chaque chiffre est noté dans `mesures.md`.

## 9. Avancement

- [ ] Phase 1 : cadrage
- [ ] Phase 2 : infrastructure
- [ ] Phase 3 : ingestion et stockage
- [ ] Phase 4 : traitement et indicateurs
- [ ] Phase 5 : machine learning
- [ ] Phase 6 : visualisation et agents
- [ ] Phase 7 : mesures, rapport, démo

## 10. Références

Sources des données et outils : à compléter.
