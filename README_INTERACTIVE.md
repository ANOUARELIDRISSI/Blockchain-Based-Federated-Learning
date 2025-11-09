# 🌐 Federated Learning avec Blockchain - Dashboard Interactif

## 📋 Vue d'ensemble

Système complet d'**apprentissage fédéré distribué** sécurisé par **blockchain** avec **dashboard web interactif** en temps réel. Le système permet de :
- ✅ Entraîner des modèles ML de manière distribuée sur plusieurs workers
- ✅ Sécuriser chaque round d'entraînement dans une blockchain
- ✅ Visualiser en temps réel les performances de chaque worker
- ✅ Appliquer un mécanisme de consensus pour pénaliser les workers de mauvaise qualité
- ✅ Contrôler l'entraînement depuis une interface web

---

## 🏗️ Architecture du Système

### **Workers (Clients Distribués)**
- Chaque worker possède une partie des données (distribution IID)
- Entraînement local sur ses données privées
- Envoi des paramètres du modèle à l'agrégateur (pas les données)
- **5 workers** par défaut (configurable)

### **Agrégateur (Serveur Central)**
- Reçoit les paramètres de tous les workers
- Agrège les modèles par **vote majoritaire (Ensemble Voting)**
- Calcule les **feature importances moyennes**
- Évalue la performance globale sur le test set

### **Blockchain**
- Enregistre chaque round d'entraînement
- **Proof of Work (PoW)** avec difficulté = 2
- Hash SHA-256 pour l'intégrité
- Validation de la chaîne complète

### **Consensus & Pénalités**
- Calcul d'un seuil : `threshold = 0.90 * moyenne_accuracy`
- Workers en dessous du seuil sont **pénalisés**
- Score de consensus : 1.0 (bon) ou 0.5 (pénalisé)
- Visualisation en temps réel des pénalités

---

## 🚀 Démarrage Rapide

### 1. **Installation**

```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
.\venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### 2. **Lancer le Dashboard Interactif**

```bash
python web_server_interactive.py
```

Le serveur démarre sur **http://localhost:5000**

### 3. **Utiliser l'Interface Web**

1. **Ouvrir le navigateur** → http://localhost:5000
2. **Configurer** :
   - Nombre de workers (2-10)
   - Nombre de rounds (1-20)
3. **Cliquer sur "Start Training"**
4. **Observer en temps réel** :
   - Progression du training
   - Performance de chaque worker
   - Paramètres envoyés/agrégés
   - Workers pénalisés par le consensus

---

## 📊 Fonctionnalités du Dashboard

### **Panneau de Contrôle** 🎮
- Configuration du nombre de workers et rounds
- Boutons Start/Stop pour contrôler l'entraînement
- Barre de progression en temps réel
- Statut actuel de l'entraînement

### **Monitoring des Workers** 👷
Pour chaque worker :
- ✅ **ID du worker**
- ✅ **Test Accuracy** (performance sur test set)
- ✅ **Training Samples** (nombre d'échantillons locaux)
- ✅ **Training Time** (temps d'entraînement local)
- ✅ **Consensus Score** (1.0 = bon, 0.5 = pénalisé)
- ⚠️ **Badge PENALIZED** si en dessous du seuil

### **Échange de Paramètres** 📤📥

#### **Paramètres Envoyés par Chaque Worker**
- Nombre d'estimateurs (arbres dans la forêt)
- Profondeur maximale des arbres
- Nombre de features utilisées
- **Top 5 Feature Importances** (importance de chaque caractéristique)

#### **Paramètres Agrégés** (après agrégation)
- **Feature Importances moyennes** (moyenne de tous les workers)
- Méthode d'agrégation utilisée
- Nombre de workers participants

### **Mécanisme de Consensus** ⚖️
- Affiche le seuil de consensus calculé
- Liste des workers pénalisés avec raisons
- Accuracy vs threshold pour chaque worker
- Statistiques globales

### **Résultats Finaux** 📈
- Nombre total de rounds complétés
- Accuracy initiale vs finale
- Amélioration de performance
- Détails complets de tous les rounds

---

## 📦 Structure des Fichiers

```
BlockChain Federated Learning/
│
├── 📄 federated_learning_ml.py      # Script principal FL
├── 📄 web_server_interactive.py     # Serveur Flask interactif
├── 📄 web_server.py                 # Serveur Flask simple (legacy)
├── 📄 src/
│   ├── blockchain.py                # Implémentation blockchain
│   ├── dataloader.py                # Chargement des données
│   └── models.py                    # Modèles ML et CNN
│
├── 📄 outputs/federated/
│   ├── fl_progress.json             # Résultats complets
│   ├── realtime_progress.json       # Données temps réel
│   └── blockchain.json              # Chaîne blockchain
│
├── 📄 synthetic_or_data_classified.csv  # Dataset (60k échantillons)
├── 📄 requirements.txt
└── 📄 README_INTERACTIVE.md
```

---

## 🔬 Détails Techniques

### **Modèle ML**
- **Type** : Random Forest (Forêt Aléatoire)
- **Estimateurs** : 50 arbres par worker
- **Profondeur** : 10 niveaux maximum
- **Features** : 8 caractéristiques environnementales
- **Classes** : 3 classes (Critique, Normal, Warning)

### **Agrégation**
- **Méthode** : Ensemble Voting (Vote Majoritaire)
- **Type de vote** : Hard voting
- **Poids** : Égaux pour tous les workers
- **Calcul** : Prédiction finale = mode des prédictions de tous les workers

### **Consensus**
```python
# Algorithme de consensus
avg_accuracy = mean([worker.accuracy for worker in workers])
threshold = 0.90 * avg_accuracy

for worker in workers:
    if worker.accuracy < threshold:
        worker.penalized = True
        worker.score = 0.5  # Pénalité
```

### **Blockchain**
- **Hash** : SHA-256
- **Difficulté** : 2 (hash doit commencer par "00")
- **Nonce** : Incrémenté jusqu'à trouver un hash valide
- **Contenu du bloc** :
  - Round number
  - Nombre de clients
  - Hash du modèle
  - Méthode d'agrégation
  - Accuracy globale

---

## 📈 Résultats Attendus

### **Performance Typique**
- **Accuracy Initiale** : ~75-85%
- **Accuracy Finale** : ~99-100%
- **Amélioration** : +15-25%
- **Temps par Round** : 5-10 secondes (5 workers, 9600 samples chacun)

### **Distribution des Données**
- **Total** : 60,000 échantillons
- **Train** : 48,000 (80%)
- **Test** : 12,000 (20%)
- **Par Worker** : 9,600 échantillons (pour 5 workers)

---

## 🎯 Cas d'Usage

### **1. Recherche en ML Distribué**
- Tester différentes stratégies d'agrégation
- Comparer IID vs Non-IID data distribution
- Analyser l'impact du nombre de workers

### **2. Sécurité et Confiance**
- Blockchain pour audit trail complet
- Consensus pour détecter les workers malveillants
- Visualisation des paramètres échangés

### **3. Éducation et Démonstration**
- Dashboard interactif pour comprendre FL
- Visualisation temps réel des concepts
- Expérimentation facile avec différentes configurations

---

## 🛠️ API Endpoints

### **POST /api/start_training**
Démarre l'entraînement avec configuration
```json
{
  "num_workers": 5,
  "num_rounds": 5
}
```

### **GET /api/training_status**
Retourne l'état actuel
```json
{
  "is_running": true,
  "current_round": 3,
  "total_rounds": 5,
  "status": "running"
}
```

### **GET /api/realtime_data**
Données en temps réel du round actuel
```json
{
  "round": 3,
  "global_accuracy": 0.9998,
  "workers": [...],
  "parameters_sent": [...],
  "consensus_data": {...}
}
```

### **GET /api/results**
Résultats finaux complets
```json
{
  "num_clients": 5,
  "num_rounds": 5,
  "initial_accuracy": 0.7698,
  "final_accuracy": 0.9998,
  "improvement": 0.2300
}
```

---

## ⚡ Optimisations Futures

### **Court Terme**
- [ ] WebSocket pour push real-time (au lieu de polling)
- [ ] Graphiques interactifs (Chart.js)
- [ ] Export des résultats en PDF
- [ ] Sauvegarde/chargement de sessions

### **Moyen Terme**
- [ ] Support pour modèles CNN (TensorFlow)
- [ ] Distribution Non-IID des données
- [ ] Agrégation FedAvg (moyenne pondérée)
- [ ] Differential Privacy

### **Long Terme**
- [ ] Déploiement distribué réel (Docker/K8s)
- [ ] Support multi-utilisateurs
- [ ] Intégration avec MLflow
- [ ] Byzantine fault tolerance

---

## 📝 Notes Importantes

⚠️ **Serveur de Développement**
- Le serveur Flask est pour développement/test uniquement
- Pour production, utiliser Gunicorn ou uWSGI

⚠️ **Performance**
- L'entraînement bloque le serveur (thread séparé)
- Pour production, utiliser Celery pour tasks asynchrones

⚠️ **Sécurité**
- Pas d'authentification dans cette version
- Blockchain locale (pas de réseau P2P)
- Pour usage interne/recherche uniquement

---

## 🤝 Contribution

Ce projet est développé pour la recherche et l'éducation en apprentissage fédéré et blockchain.

**Auteur** : Développé avec GitHub Copilot  
**Date** : Novembre 2025  
**Licence** : MIT (usage éducatif)

---

## 📚 Références

1. McMahan et al. (2017) - "Communication-Efficient Learning of Deep Networks from Decentralized Data"
2. Konečný et al. (2016) - "Federated Learning: Strategies for Improving Communication Efficiency"
3. Nakamoto (2008) - "Bitcoin: A Peer-to-Peer Electronic Cash System"

---

## 🎉 Résumé des Fonctionnalités

✅ **5 Workers distribués** avec données locales  
✅ **Agrégation par vote majoritaire**  
✅ **Blockchain avec Proof of Work**  
✅ **Consensus avec pénalités automatiques**  
✅ **Dashboard web interactif**  
✅ **Monitoring temps réel**  
✅ **Visualisation des paramètres échangés**  
✅ **Accuracy: 99.98%** sur le dataset  
✅ **Interface de contrôle complète**  

**Prêt à démarrer ? → `python web_server_interactive.py` 🚀**
