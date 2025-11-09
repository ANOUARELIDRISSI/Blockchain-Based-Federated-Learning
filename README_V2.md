# 🌐 Federated Learning avec Blockchain - Dashboard Complet V2

## 📋 Vue d'ensemble

Système d'apprentissage fédéré sécurisé par blockchain avec dashboard interactif complet permettant de :
- ✅ Choisir le modèle de machine learning (Random Forest, SVM, Logistic Regression)
- ✅ Sélectionner la méthode d'agrégation (Average, Weighted, Max, Median)
- ✅ Visualiser la blockchain après chaque round
- ✅ Voir la distribution des données entre workers
- ✅ Faire des prédictions avec le modèle entraîné
- ✅ Monitorer le consensus et les pénalités

## 🚀 Démarrage Rapide

### 1. Installation
```bash
# Activer l'environnement virtuel
.\venv\Scripts\Activate

# Les dépendances sont déjà installées
```

### 2. Lancer le Dashboard
```bash
python app_v2.py
```

### 3. Accéder au Dashboard
Ouvrez votre navigateur à : **http://localhost:5000**

## 🎯 Fonctionnalités

### 🏋️ Tab "Training"
Configure et lance l'entraînement fédéré :
- **Number of Workers** : Nombre de clients participants (2-10)
- **Number of Rounds** : Nombre de rounds d'entraînement (1-20)
- **Model Type** : Choix du modèle ML
  - Random Forest (par défaut, meilleure précision)
  - SVM (Support Vector Machine)
  - Logistic Regression (plus rapide)
- **Aggregation Method** : Méthode d'agrégation des modèles
  - Average : Vote majoritaire simple
  - Weighted : Pondéré par l'accuracy de chaque worker
  - Max : Prend uniquement le meilleur worker
  - Median : Vote médian

**Boutons** :
- ▶️ Start Training : Lance l'entraînement
- ⏹️ Stop Training : Arrête l'entraînement

**Statut en temps réel** :
- Affiche le round actuel
- Modèle et méthode d'agrégation utilisés
- Tableau de progression avec accuracy par round

### 🔗 Tab "Blockchain"
Explore la blockchain générée :
- **Visualisation des blocs** : Chaque round crée un nouveau bloc
- **Informations par bloc** :
  - Hash du bloc (preuve de travail)
  - Hash du bloc précédent (chaînage)
  - Timestamp
  - Nonce (proof-of-work)
  - Accuracy globale du round
  - Données du round

**Sécurité** :
- Chaque bloc est miné avec difficulté = 2 (hash doit commencer par "00")
- Chaîne vérifiable et immuable
- Enregistrement permanent de l'historique

### 👥 Tab "Workers"
Détails sur chaque worker participant :
- **Worker ID** : Identifiant unique
- **Accuracy** : Précision du modèle local sur test set
- **Samples** : Nombre d'échantillons d'entraînement
- **Score** : Score de consensus (1.0 = bon, 0.5 = pénalisé)
- **Status** : Indication si le worker est pénalisé

**Fonctionnalité interactive** :
- Cliquez sur un worker pour voir ses paramètres détaillés
- Feature importances complètes
- Configuration du modèle
- Distribution des données

### 📊 Tab "Data Split"
Visualise comment les données sont distribuées :
- **Total Samples** : Nombre total d'échantillons
- **Number of Clients** : Nombre de workers
- **Tableau par worker** :
  - Nombre d'échantillons
  - Distribution par classe (Normal, Warning, Critique)

**Utile pour** :
- Vérifier l'équilibre des données
- Détecter les biais de distribution
- Comprendre l'allocation IID (Independent and Identically Distributed)

### 🔮 Tab "Predict"
Interface de prédiction interactive :
- **Formulaire** : 8 features à remplir
  - Température (°C)
  - Humidité relative (%)
  - Pression différentielle (Pa)
  - Particules PM2.5 (µg/m³)
  - Particules PM10 (µg/m³)
  - CO2 (ppm)
  - COV - Composés Organiques Volatils (µg/m³)
  - Débit de ventilation (renouvellements/h)

- **Résultat** : Classification en 3 catégories
  - **Normal** : Qualité d'air acceptable
  - **Warning** : Qualité d'air dégradée
  - **Critique** : Qualité d'air dangereuse
  - Confidence score (pourcentage de confiance)

### 🛡️ Tab "Consensus"
Mécanisme de consensus et pénalités :
- **Consensus Threshold** : Seuil minimum (90% de l'accuracy moyenne)
- **Average Accuracy** : Accuracy moyenne de tous les workers
- **Penalized Workers** : Liste des workers sous-performants

**Règles de consensus** :
- Threshold = 0.90 × accuracy_moyenne
- Workers en-dessous : score = 0.5 (pénalisé)
- Workers au-dessus : score = 1.0 (bon)
- Affichage visuel des pénalités

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Web Dashboard (Port 5000)               │
│  Training │ Blockchain │ Workers │ Data │ Predict │ Consensus│
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTP API
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                    Flask Server (app_v2.py)                 │
│  /api/start_training  │  /api/blockchain  │  /api/predict   │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ Threading
                      │
┌─────────────────────▼───────────────────────────────────────┐
│         Federated Learning Engine (federated_learning_ml.py) │
│  - Multi-model support (RF, SVM, LR)                        │
│  - Multi-aggregation (Average, Weighted, Max, Median)       │
│  - Consensus mechanism                                       │
└─────────────┬───────────────────────────────────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
┌───▼────┐        ┌─────▼─────┐
│ Workers │        │ Blockchain │
│ 1 to 10 │───────▶│  PoW d=2   │
└─────────┘        └───────────┘
```

## 📁 Structure des Fichiers

```
e:\BlockChain Federated learning\
├── app_v2.py                      # Serveur Flask V2 (nouveau)
├── dashboard_complete.html        # Dashboard HTML complet
├── federated_learning_ml.py       # Moteur FL (modifié pour multi-modèles)
├── src/
│   ├── blockchain.py              # Blockchain avec PoW
│   ├── dataloader.py              # Chargement des données
│   └── models.py                  # Définitions des modèles
├── outputs/federated/
│   ├── fl_progress.json          # Résultats finaux
│   ├── realtime_progress.json    # Progression temps réel
│   └── blockchain.json           # Blockchain sauvegardée
├── synthetic_or_data_classified.csv  # Dataset (60,000 échantillons)
└── requirements.txt              # Dépendances

Fichiers legacy (anciens):
├── app.py                        # Ancien serveur (version 1)
└── README.md                     # Ancien README
```

## 🔧 API Endpoints

### POST /api/start_training
Lance l'entraînement fédéré
```json
{
  "num_workers": 5,
  "num_rounds": 5,
  "model_type": "random_forest",
  "aggregation_method": "average"
}
```

### POST /api/stop_training
Arrête l'entraînement en cours

### GET /api/training_status
Retourne le statut actuel
```json
{
  "is_running": true,
  "current_round": 3,
  "total_rounds": 5,
  "status": "running",
  "model_type": "random_forest",
  "aggregation_method": "average"
}
```

### GET /api/realtime_data
Données temps réel du round en cours
```json
{
  "round": 3,
  "workers": [...],
  "parameters_sent": [...],
  "aggregated_params": {...},
  "consensus_data": {...}
}
```

### GET /api/blockchain
Blockchain complète
```json
{
  "chain": [
    {
      "index": 0,
      "timestamp": "...",
      "hash": "00...",
      "previous_hash": "0",
      "data": {...},
      "nonce": 137
    }
  ],
  "is_valid": true
}
```

### POST /api/predict
Fait une prédiction
```json
{
  "features": [20.0, 50.0, 10.0, 15.0, 25.0, 800.0, 100.0, 2.0]
}
```
Retourne:
```json
{
  "prediction": "Normal",
  "confidence": 0.95,
  "features": [...]
}
```

### GET /api/data_split
Informations sur la distribution des données
```json
{
  "num_clients": 5,
  "total_samples": 48000,
  "clients": [
    {
      "client_id": 1,
      "num_samples": 9600,
      "data_distribution": {"0": 3200, "1": 3200, "2": 3200}
    }
  ]
}
```

## 📊 Modèles Disponibles

### 1. Random Forest (Recommandé)
- **Accuracy** : ~99.96%
- **Speed** : Rapide
- **Paramètres** : 50 estimators, max_depth=10
- **Avantages** : Meilleure précision, feature importances

### 2. Support Vector Machine (SVM)
- **Accuracy** : ~95-98%
- **Speed** : Moyen
- **Paramètres** : RBF kernel, C=1.0
- **Avantages** : Bon pour données non-linéaires

### 3. Logistic Regression
- **Accuracy** : ~90-95%
- **Speed** : Très rapide
- **Paramètres** : max_iter=1000, multinomial
- **Avantages** : Rapide, interprétable

## 🎲 Méthodes d'Agrégation

### 1. Average (Majority Vote)
- Vote majoritaire simple
- Chaque worker a le même poids
- **Usage** : Distribution IID équilibrée

### 2. Weighted (Par Accuracy)
- Pondéré par l'accuracy de chaque worker
- Meilleurs workers ont plus de poids
- **Usage** : Workers de qualité variable

### 3. Max (Best Client)
- Utilise uniquement le meilleur worker
- Ignore les autres workers
- **Usage** : Un worker très supérieur

### 4. Median
- Vote médian
- Résistant aux outliers
- **Usage** : Workers avec variations importantes

## 🔐 Sécurité & Blockchain

### Proof of Work
- Difficulté : 2 (hash commence par "00")
- Algorithme : SHA-256
- ~100-400 essais par bloc

### Chaînage
- Chaque bloc contient le hash du précédent
- Modification = invalidation de toute la chaîne
- Vérification avec `is_chain_valid()`

### Enregistrements
- Genesis block : Initialisation
- Blocks 1-N : Un bloc par round
- Données : accuracy, model_hash, aggregation_method

## 📈 Résultats Typiques

### Configuration Standard (5 workers, 5 rounds, Random Forest)
- **Accuracy initiale** : ~72%
- **Accuracy finale** : ~99.96%
- **Amélioration** : +27%
- **Temps par round** : ~5-7 secondes
- **Temps total** : ~30-40 secondes

### Consensus
- **Threshold** : 90% de l'accuracy moyenne
- **Workers pénalisés** : Généralement 0 (tous performants)
- **Distribution** : IID équilibré (~9,600 samples/worker)

## 🐛 Troubleshooting

### Le serveur ne démarre pas
```bash
# Vérifier que le port 5000 est libre
netstat -ano | findstr :5000

# Arrêter le processus si nécessaire
Stop-Process -Id <PID>
```

### L'entraînement ne démarre pas
- Vérifier que le fichier `synthetic_or_data_classified.csv` existe
- Vérifier les logs dans le terminal
- Essayer avec moins de workers (2-3)

### Erreur "No module named sklearn"
```bash
# Réinstaller scikit-learn
pip install scikit-learn==1.7.2
```

### Dashboard ne charge pas les données
- Vérifier que l'entraînement est terminé
- Rafraîchir la page
- Vérifier le dossier `outputs/federated/`

## 🎯 Utilisation Recommandée

### Pour la démo
```
Workers: 5
Rounds: 5
Model: Random Forest
Aggregation: Average
```

### Pour tester différents modèles
```
Rounds: 3 (plus rapide)
Workers: 3
Tester: RF, SVM, LR successivement
```

### Pour tester l'agrégation
```
Workers: 5
Model: Random Forest
Tester: Average, Weighted, Max, Median
```

## 📚 Documentation Technique

### Classes Principales

#### FederatedMLClient
```python
client = FederatedMLClient(
    client_id=1, 
    X_data=X, 
    y_data=y,
    model_type='random_forest'  # nouveau paramètre
)
```

#### FederatedMLServer
```python
server = FederatedMLServer(
    blockchain_enabled=True,
    aggregation_method='average'  # nouveau paramètre
)
```

### Callback pour Temps Réel
```python
def callback(round_num, data):
    """Appelé après chaque round"""
    print(f"Round {round_num}: {data['global_accuracy']}")
```

## 🎓 Concepts

### Apprentissage Fédéré
- Entraînement décentralisé
- Données restent locales
- Seuls les paramètres sont partagés

### Blockchain
- Registre immuable
- Preuve de travail
- Traçabilité complète

### Consensus
- Validation de la qualité
- Pénalisation des mauvais workers
- Fiabilité du système

## 🔮 Prochaines Étapes (Futures)

- [ ] Support CNN pour images
- [ ] Visualisation graphique (Chart.js)
- [ ] Export des résultats (PDF, CSV)
- [ ] Distribution non-IID
- [ ] Attaques Byzantine
- [ ] Confidentialité différentielle

## 📞 Support

Pour toute question ou problème :
1. Vérifier ce README
2. Consulter les logs dans le terminal
3. Vérifier les fichiers dans `outputs/federated/`

## 📄 License

Projet éducatif - 2025
