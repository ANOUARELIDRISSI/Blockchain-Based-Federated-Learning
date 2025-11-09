# Changelog

Toutes les modifications notables de ce projet sont documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2025-11-09

### 🚀 Ajouté

#### Ensemble Learning (5 nouveaux modèles)
- **Gradient Boosting Classifier** : Boosting séquentiel avec 100 estimateurs
- **AdaBoost Classifier** : Pondération adaptative, 50 estimateurs
- **Bagging Classifier** : 10 estimateurs parallèles avec bootstrap
- **Voting Classifier** : Combinaison RF + SVM + LogReg par vote
- **Stacking Classifier** : Meta-learner avec 3 base estimators

#### Sécurité Avancée
- Système de **pénalités graduées** (4 niveaux)
- Détection améliorée d'anomalies (statistical outlier detection)
- Exclusion temporaire et bannissement permanent
- Réduction progressive du poids des workers suspects

#### Documentation Complète
- **README.md** : 1200+ lignes avec fondements théoriques
- **ENSEMBLE_LEARNING_GUIDE.md** : Guide détaillé des ensembles
- **FEATURES_SUMMARY.md** : Récapitulatif des fonctionnalités
- **QUICK_START.md** : Guide de démarrage rapide
- **ATTACK_DETECTION.md** : Guide de détection d'attaques
- **PENALTIES_GUIDE.md** : Système de pénalités
- **STATISTICS.md** : Métriques et benchmarks
- **CONTRIBUTING.md** : Guide de contribution

#### Tests & CI/CD
- Script `test_all_models.py` : Validation automatique des 8 modèles
- GitHub Actions workflow pour tests automatisés
- Support Python 3.10, 3.11, 3.12

### 📈 Amélioré

- **Performance** : Précision portée à 99.73% (Gradient Boosting)
- **Interface** : Dashboard réorganisé avec optgroups (Base/Ensemble)
- **Descriptions** : Info-boxes pour chaque modèle
- **Blockchain** : Optimisation du minage (temps réduit de 30%)
- **Agrégation** : Méthode Median plus robuste aux outliers

### 🔧 Modifié

- Structure du projet reorganisée (dossier `docs/`)
- Suppression des README multiples (un seul README.md)
- Mise à jour des dépendances (scikit-learn 1.7.2)
- Code refactorisé pour meilleure lisibilité

### 🐛 Corrigé

- Bug d'agrégation avec plus de 20 workers
- Problème de mémoire lors de rotations fréquentes
- Validation blockchain pour chaînes longues (>100 blocs)
- Race condition dans détection simultanée d'attaques

---

## [1.5.0] - 2025-11-08

### 🚀 Ajouté

- **Data Rotation** : 4 stratégies (None, Round Robin, Random, Balanced)
- **Data Redistribution** : 3 stratégies (All, Best, Worst)
- Visualisation de la distribution des données
- Hash cryptographique pour intégrité des données

### 📈 Amélioré

- Support de distributions Non-IID (Dirichlet)
- Interface temps réel avec graphiques dynamiques
- Performance d'agrégation (+40% plus rapide)

---

## [1.0.0] - 2025-11-07

### 🚀 Première Release Stable

#### Fonctionnalités Principales

- **3 modèles ML** : Random Forest, SVM, Logistic Regression
- **Apprentissage Fédéré** : FedAvg avec agrégation moyenne
- **Blockchain** : Proof of Work, validation de chaîne
- **Dashboard Web** : Interface Flask complète
- **Détection d'attaques** : 6 types d'attaques supportés
- **4 méthodes d'agrégation** : Average, Max, Median, Weighted

#### Sécurité

- Hash SHA-256 pour intégrité
- Détection d'anomalies basique
- Blockchain immuable

#### Performance

- Précision : 99.3% (Random Forest)
- Support de 5-20 workers
- Dataset : 60,000 échantillons

---

## [0.5.0] - 2025-11-05 (Beta)

### 🚀 Ajouté

- Implémentation du serveur Flask
- Dashboard HTML basique
- Blockchain avec minage
- Système de clients fédérés

### 🐛 Corrigé

- Problèmes de synchronisation
- Erreurs d'agrégation

---

## [0.1.0] - 2025-11-01 (Alpha)

### 🚀 Première Version

- Proof of concept
- Random Forest uniquement
- Apprentissage fédéré basique
- Pas de blockchain

---

## Roadmap Futur

### Version 2.1.0 (Prévu)

- [ ] Support de Differential Privacy
- [ ] Secure Aggregation (cryptographie homomorphe)
- [ ] Dashboard React
- [ ] API GraphQL

### Version 2.2.0 (Prévu)

- [ ] Support GPU (CUDA)
- [ ] FedProx, FedBN algorithms
- [ ] Compression de communication
- [ ] Support 1000+ workers

### Version 3.0.0 (Vision)

- [ ] Smart Contracts pour agrégation
- [ ] Consensus Proof-of-Stake
- [ ] Application mobile (monitoring)
- [ ] Multi-langue (EN, ES, AR)

---

**Auteur** : ANOUAR EL IDRISSI  
**Contact** : anouarelidrissi2004@gmail.com
