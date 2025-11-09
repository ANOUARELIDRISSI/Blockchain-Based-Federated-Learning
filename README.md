# 🌐 Blockchain Federated Learning - Classification de la Qualité de l'Air

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13+-orange.svg)](https://www.tensorflow.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📋 Table des Matières

- [Vue d'Ensemble](#-vue-densemble)
- [Architecture](#-architecture)
- [Fonctionnalités](#-fonctionnalités)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Structure du Projet](#-structure-du-projet)
- [Résultats](#-résultats)
- [Technologies](#-technologies)
- [Contribuer](#-contribuer)

---

## 🎯 Vue d'Ensemble

Ce projet implémente un système complet d'**apprentissage fédéré sécurisé par blockchain** pour la classification de la qualité de l'air. Le système combine :

- 🤖 **Machine Learning traditionnel** (Random Forest, SVM, Gradient Boosting, Logistic Regression)
- 🧠 **Deep Learning avec CNN** optimisé pour les données de capteurs
- 🌐 **Apprentissage Fédéré** avec agrégation FedAvg
- 🔗 **Blockchain** pour garantir l'intégrité et la traçabilité

### 📊 Cas d'Usage

Le système analyse des données de capteurs environnementaux pour classifier la qualité de l'air en trois catégories :
- ✅ **Normal** : Qualité de l'air acceptable
- ⚠️ **Warning** : Qualité de l'air moyenne nécessitant surveillance
- 🚨 **Critique** : Qualité de l'air dangereuse nécessitant action immédiate

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SYSTÈME COMPLET                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────┐      ┌──────────────────┐                │
│  │   Données CSV    │─────▶│   DataLoader     │                │
│  │  (60k samples)   │      │  Preprocessing   │                │
│  └──────────────────┘      └──────────────────┘                │
│                                     │                             │
│                                     ▼                             │
│         ┌───────────────────────────────────────────┐           │
│         │        MODÈLES DE CLASSIFICATION          │           │
│         ├───────────────────────────────────────────┤           │
│         │                                             │           │
│         │  ML Traditionnel    │    Deep Learning    │           │
│         │  ────────────────   │    ─────────────    │           │
│         │  • Random Forest    │    • CNN 1D         │           │
│         │  • SVM              │    • 3 Conv Blocks  │           │
│         │  • Gradient Boost   │    • Batch Norm     │           │
│         │  • Log Regression   │    • Dropout        │           │
│         │                                             │           │
│         └───────────────────────────────────────────┘           │
│                                     │                             │
│                                     ▼                             │
│         ┌───────────────────────────────────────────┐           │
│         │      APPRENTISSAGE FÉDÉRÉ (FedAvg)        │           │
│         ├───────────────────────────────────────────┤           │
│         │                                             │           │
│         │  ┌─────────┐  ┌─────────┐  ┌─────────┐   │           │
│         │  │Client 1 │  │Client 2 │  │Client N │   │           │
│         │  │ Local   │  │ Local   │  │ Local   │   │           │
│         │  │Training │  │Training │  │Training │   │           │
│         │  └────┬────┘  └────┬────┘  └────┬────┘   │           │
│         │       └────────────┼────────────┘         │           │
│         │                    ▼                       │           │
│         │         ┌──────────────────┐              │           │
│         │         │  Serveur Central │              │           │
│         │         │   Agrégation     │              │           │
│         │         │    (FedAvg)      │              │           │
│         │         └────────┬─────────┘              │           │
│         │                  │                         │           │
│         └──────────────────┼─────────────────────────┘           │
│                            ▼                                     │
│         ┌───────────────────────────────────────────┐           │
│         │           BLOCKCHAIN SECURITY             │           │
│         ├───────────────────────────────────────────┤           │
│         │                                             │           │
│         │  Block 0    Block 1    Block 2    Block N │           │
│         │  ┌─────┐   ┌─────┐   ┌─────┐   ┌─────┐   │           │
│         │  │Genesis├─▶│Round├─▶│Round├─▶│Round│   │           │
│         │  │       │  │  1  │  │  2  │  │  N  │   │           │
│         │  └─────┘   └─────┘   └─────┘   └─────┘   │           │
│         │                                             │           │
│         │  • Hash des poids du modèle                │           │
│         │  • Horodatage immutable                    │           │
│         │  • Traçabilité complète                    │           │
│         │  • Preuve de travail (PoW)                 │           │
│         │                                             │           │
│         └───────────────────────────────────────────┘           │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Fonctionnalités

### 🤖 Classification ML/DL

- **4 modèles ML traditionnels** avec comparaison de performances
- **CNN 1D optimisé** pour les séries temporelles de capteurs
- **Preprocessing automatique** : normalisation, encodage des labels
- **Évaluation complète** : accuracy, rapport de classification, matrices de confusion
- **Visualisations** : courbes d'apprentissage, comparaisons de modèles

### 🌐 Apprentissage Fédéré

- **Distribution IID/non-IID** des données entre clients
- **Agrégation FedAvg** pour combiner les modèles locaux
- **Simulation multi-clients** (configurable)
- **Évaluation round par round** du modèle global
- **Graphiques de progression** de l'apprentissage

### 🔗 Sécurité Blockchain

- **Hash SHA-256** des poids du modèle
- **Preuve de travail** (Proof of Work) paramétrable
- **Chaîne immutable** avec validation automatique
- **Traçabilité complète** de tous les rounds FL
- **Export JSON** de la blockchain
- **Détection d'altération** automatique

---

## 🚀 Installation

### Prérequis

- Python 3.8 ou supérieur
- pip

### Étapes d'Installation

1. **Cloner le repository**
```bash
git clone <votre-repo>
cd "BlockChain Federated learning"
```

2. **Créer un environnement virtuel** (recommandé)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# ou
source venv/bin/activate  # Linux/Mac
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

---

## 💻 Utilisation

### 1️⃣ Entraînement des Modèles ML et CNN

Entraîne et compare tous les modèles de classification :

```bash
python train.py
```

**Résultats produits :**
- `outputs/ml_models.pkl` : Modèles ML entraînés
- `outputs/cnn_model.h5` : Modèle CNN entraîné
- `outputs/training_history.png` : Historique d'entraînement CNN
- `outputs/confusion_matrix_ml.png` : Matrice de confusion ML
- `outputs/confusion_matrix_cnn.png` : Matrice de confusion CNN
- `outputs/model_comparison.png` : Comparaison de tous les modèles

### 2️⃣ Apprentissage Fédéré avec Blockchain

Lance le pipeline complet d'apprentissage fédéré sécurisé :

```bash
python federated_learning.py
```

**Configuration dans le script :**
```python
NUM_CLIENTS = 5              # Nombre de clients fédérés
NUM_ROUNDS = 10              # Nombre de rounds FL
EPOCHS_PER_CLIENT = 5        # Époques d'entraînement local
DISTRIBUTION = 'iid'         # 'iid' ou 'non-iid'
BLOCKCHAIN_ENABLED = True    # Activer/désactiver blockchain
```

**Résultats produits :**
- `outputs/federated/federated_model.h5` : Modèle global final
- `outputs/federated/blockchain.json` : Blockchain complète
- `outputs/federated/federated_learning_progress.png` : Évolution de la précision

### 3️⃣ Démonstration de la Blockchain

Teste la blockchain indépendamment :

```bash
python -m src.blockchain
```

---

## 📁 Structure du Projet

```
BlockChain Federated learning/
│
├── 📄 synthetic_or_data_classified.csv   # Dataset (60k échantillons)
│
├── 📂 src/                                # Code source principal
│   ├── 📄 dataloader.py                   # Chargement et preprocessing des données
│   ├── 📄 models.py                       # Modèles ML et CNN
│   └── 📄 blockchain.py                   # Implémentation blockchain
│
├── 📄 train.py                            # Script d'entraînement principal
├── 📄 federated_learning.py               # Pipeline d'apprentissage fédéré
│
├── 📄 requirements.txt                    # Dépendances Python
├── 📄 README.md                           # Documentation (ce fichier)
│
└── 📂 outputs/                            # Résultats et modèles (généré)
    ├── 📂 federated/                      # Résultats FL
    │   ├── federated_model.h5
    │   ├── blockchain.json
    │   └── federated_learning_progress.png
    │
    ├── ml_models.pkl
    ├── cnn_model.h5
    ├── training_history.png
    ├── confusion_matrix_ml.png
    ├── confusion_matrix_cnn.png
    └── model_comparison.png
```

---

## 📊 Résultats

### Données

- **60 000 échantillons** avec 8 features :
  - 🌡️ Température (°C)
  - 💧 Humidité relative (%)
  - 📏 Pression différentielle (Pa)
  - 🔬 Particules PM2.5 (µg/m³)
  - 🔬 Particules PM10 (µg/m³)
  - 💨 CO2 (ppm)
  - ⚗️ COV - Composés Organiques Volatils (µg/m³)
  - 💨 Débit de ventilation (renouvellements/h)

- **3 classes de sortie** :
  - Normal
  - Warning
  - Critique

### Performances Attendues

| Modèle                | Précision Typique |
|-----------------------|-------------------|
| Random Forest         | ~92-95%          |
| Gradient Boosting     | ~91-94%          |
| SVM                   | ~88-92%          |
| Logistic Regression   | ~85-89%          |
| **CNN 1D**            | **~94-97%**      |

### Avantages de l'Apprentissage Fédéré

- ✅ **Confidentialité** : Les données restent locales chez chaque client
- ✅ **Scalabilité** : Ajout facile de nouveaux clients
- ✅ **Robustesse** : Tolérance aux clients défaillants
- ✅ **Traçabilité** : Blockchain enregistre chaque round
- ✅ **Intégrité** : Détection automatique des altérations

---

## 🛠️ Technologies

### Machine Learning & Deep Learning
- **TensorFlow 2.13+** : Construction et entraînement du CNN
- **scikit-learn 1.3+** : Modèles ML traditionnels
- **NumPy** : Calculs numériques
- **Pandas** : Manipulation de données

### Visualisation
- **Matplotlib** : Graphiques et courbes
- **Seaborn** : Matrices de confusion

### Sécurité
- **hashlib** : Hashing SHA-256
- **Blockchain custom** : Implémentation from scratch avec Proof of Work

---

## 🔬 Concepts Techniques

### Apprentissage Fédéré (FedAvg)

L'algorithme **Federated Averaging** agrège les modèles locaux :

$$
w_{t+1} = \frac{1}{K} \sum_{k=1}^{K} w_k^{(t+1)}
$$

Où :
- $w_{t+1}$ = poids globaux au round $t+1$
- $K$ = nombre de clients
- $w_k^{(t+1)}$ = poids locaux du client $k$

### Architecture CNN

```
Input (8 features) → Reshape (8, 1)
  ↓
Conv1D (64) → BatchNorm → MaxPool → Dropout(0.3)
  ↓
Conv1D (128) → BatchNorm → MaxPool → Dropout(0.3)
  ↓
Conv1D (256) → BatchNorm → GlobalAvgPool → Dropout(0.4)
  ↓
Dense (128) → BatchNorm → Dropout(0.5)
  ↓
Dense (64) → Dropout(0.3)
  ↓
Dense (3, softmax) → Output [Normal, Warning, Critique]
```

### Blockchain

Chaque bloc contient :
```json
{
  "index": 1,
  "timestamp": 1699459200.123,
  "data": {
    "round": 1,
    "num_clients": 5,
    "model_hash": "a3f7c9...",
    "aggregation_method": "FedAvg",
    "accuracy": 0.89
  },
  "previous_hash": "0000a1b2c3...",
  "nonce": 12547,
  "hash": "0000d4e5f6..."
}
```

---

## 📈 Roadmap

- [ ] Support des autres algorithmes FL (FedProx, FedOpt)
- [ ] Interface web pour visualisation en temps réel
- [ ] Support multi-GPU pour entraînement distribué
- [ ] Déploiement Docker/Kubernetes
- [ ] API REST pour prédictions
- [ ] Dashboard de monitoring

---

## 👥 Contribuer

Les contributions sont les bienvenues ! Pour contribuer :

1. Forkez le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add AmazingFeature'`)
4. Pushez vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

---

## 📝 License

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

## 📧 Contact

Pour toute question ou suggestion :

- 📧 Email : votre.email@example.com
- 💼 LinkedIn : [Votre Profil](https://linkedin.com/in/votreprofil)
- 🐦 Twitter : [@VotreCompte](https://twitter.com/votrecompte)

---

## 🙏 Remerciements

- Dataset de qualité de l'air synthétique
- Communauté TensorFlow et scikit-learn
- Recherche en Federated Learning (Google, OpenMined)
- Tutoriels Blockchain

---

<div align="center">

**⭐ Si ce projet vous a aidé, n'hésitez pas à lui donner une étoile ! ⭐**

Made with ❤️ and 🐍 Python

</div>
