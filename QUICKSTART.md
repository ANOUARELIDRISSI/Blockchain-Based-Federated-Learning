# 🚀 Quick Start - 5 Minutes# 🚀 Guide de Démarrage Rapide - Blockchain Federated Learning



## Installation Rapide## ✅ Ce qui a été créé



```bashVotre projet est maintenant complètement fonctionnel avec :

# 1. Cloner le projet

git clone https://github.com/votre-repo/blockchain-federated-learning.git### 📦 **Fichiers Principaux**

cd blockchain-federated-learning

1. **`src/models.py`** - Modèles ML et CNN

# 2. Créer environnement virtuel2. **`src/dataloader.py`** - Chargeur de données

python -m venv venv3. **`src/blockchain.py`** - Implémentation blockchain

venv\Scripts\activate  # Windows4. **`train.py`** - Script d'entraînement des modèles

source venv/bin/activate  # Linux/Mac5. **`federated_learning.py`** - Pipeline d'apprentissage fédéré

6. **`web_server.py`** - Serveur web Flask

# 3. Installer dépendances7. **`web/dashboard.html`** - Interface web interactive

pip install -r requirements.txt8. **`generate_demo_data.py`** - Générateur de données de démo



# 4. Lancer le serveur---

python app_v2.py

```## 🎯 **Comment Utiliser le Projet**



## Premier Test (30 secondes)### **Option 1 : Démarrage Rapide avec Données de Démo** ⚡



1. Ouvrir : **http://localhost:5000**```powershell

# 1. Activer l'environnement virtuel

2. Configuration recommandée :.\venv\Scripts\Activate.ps1

   - **Model** : Gradient Boosting

   - **Workers** : 5# 2. Générer des données de démonstration

   - **Rounds** : 5python generate_demo_data.py

   - **Aggregation** : Average

   - **Attacks** : None# 3. Lancer le dashboard web

python web_server.py

3. Cliquer **"Start Training"**

# 4. Ouvrir votre navigateur sur

4. Observer :http://localhost:5000

   - ✅ Précision : ~99.7%```

   - ✅ Blockchain : 5 blocs minés

   - ✅ Temps : ~10 secondes**✅ Le dashboard est maintenant accessible !**



## Test Avancé (2 minutes)---



**Scénario : Détection d'attaques**### **Option 2 : Entraînement Complet (Nécessite Python 3.10)** 🔬



```⚠️ **Note** : TensorFlow a des problèmes de compatibilité avec Python 3.12. Pour un entraînement complet :

Model      : Random Forest

Workers    : 10#### **Solution A : Utiliser Python 3.10**

Rounds     : 10

Attacks    : 30% Byzantine```powershell

Aggregation: Median# Créer un nouvel environnement avec Python 3.10

```py -3.10 -m venv venv310

.\venv310\Scripts\Activate.ps1

**Résultat attendu** :pip install -r requirements.txt

- 🛡️ 3 workers détectés et bannis

- ✅ Précision maintenue > 98%# Lancer l'entraînement

- 📊 Visualisation des pénalitéspython federated_learning.py



## Vérifier Installation# Lancer le dashboard

python web_server.py

```bash```

# Test de tous les modèles

python test_all_models.py#### **Solution B : Utiliser les données de démo (Déjà fait ✅)**



# Résultat :Les données de démonstration sont déjà générées et le dashboard fonctionne !

# ✅ 8/8 modèles compatibles

```---



## Structure des Fichiers## 🌐 **Dashboard Web - Fonctionnalités**



```Le dashboard affiche :

📄 README.md              → Documentation complète

📄 app_v2.py              → Serveur Flask (lancer ici)### **1. Statistiques Globales**

📄 dashboard_complete.html → Interface web- 📊 Nombre de blocs blockchain

📂 docs/                  → Guides détaillés- 🔄 Nombre de rounds FL

📂 src/                   → Code source- 🎯 Précision finale du modèle

```- ✅ État de validation de la blockchain



## Prochaines Étapes### **2. Progression de l'Apprentissage Fédéré**

- 📈 Graphique d'évolution de la précision

1. 📖 Lire le [README complet](README.md)- 📊 Configuration (clients, rounds, distribution)

2. 🧪 Tester différents modèles- 📉 Barre de progression

3. 🔐 Explorer les mécanismes de sécurité

4. 🌐 Voir la blockchain explorer### **3. Blockchain - Chaîne de Blocs**

- 🔗 Visualisation de tous les blocs

## Besoin d'Aide ?- 🔒 Hash de chaque bloc

- ⏰ Horodatage

📧 **ANOUAR EL IDRISSI**  - 📝 Données de chaque round

[anouarelidrissi2004@gmail.com](mailto:anouarelidrissi2004@gmail.com)

### **4. Détails des Rounds**

## Ressources- 🎯 Précision de chaque round

- 📊 Évolution round par round

- 📚 [Guide Ensemble Learning](docs/ENSEMBLE_LEARNING_GUIDE.md)

- 🛡️ [Guide Attaques](docs/ATTACK_DETECTION.md)---

- ⚙️ [Features Summary](docs/FEATURES_SUMMARY.md)

## 📊 **Structure des Données Générées**

---

```

**Prêt en 5 minutes ! Bon apprentissage fédéré ! 🎉**outputs/

└── federated/
    ├── blockchain.json       # Blockchain complète
    ├── fl_progress.json      # Progression de l'apprentissage
    └── federated_learning_progress.png  # (si entraînement complet)
```

---

## 🔧 **API Endpoints**

Le serveur web expose 3 endpoints :

### **1. GET `/api/status`**
```json
{
  "blockchain_available": true,
  "progress_available": true,
  "total_blocks": 10,
  "total_rounds": 9,
  "final_accuracy": 0.96,
  "is_valid": true
}
```

### **2. GET `/api/blockchain`**
```json
{
  "blockchain": [...],
  "difficulty": 2,
  "length": 10,
  "is_valid": true
}
```

### **3. GET `/api/progress`**
```json
{
  "num_clients": 5,
  "num_rounds": 9,
  "distribution": "iid",
  "initial_accuracy": 0.65,
  "final_accuracy": 0.96,
  "improvement": 0.31,
  "rounds": [...]
}
```

---

## 🎨 **Fonctionnalités du Dashboard**

- **🔄 Auto-refresh** : Les données se mettent à jour automatiquement toutes les 5 secondes
- **📊 Graphique interactif** : Utilise Chart.js pour visualiser l'évolution
- **🎯 Responsive** : S'adapte à tous les écrans
- **🌈 Design moderne** : Interface intuitive avec gradient purple/blue

---

## 🛠️ **Dépannage**

### **Problème : TensorFlow ne s'importe pas**
**Solution** : Utilisez Python 3.10 ou les données de démo

### **Problème : Port 5000 déjà utilisé**
**Solution** : 
```python
# Dans web_server.py, ligne 93, changez le port
app.run(debug=True, port=5001)  # Utilisez 5001 au lieu de 5000
```

### **Problème : Dashboard vide**
**Solution** :
```powershell
# Régénérez les données de démo
python generate_demo_data.py
```

---

## 📝 **Fichiers Importants**

| Fichier | Description |
|---------|-------------|
| `requirements.txt` | Dépendances Python |
| `README.md` | Documentation principale |
| `QUICKSTART.md` | Ce guide (démarrage rapide) |
| `synthetic_or_data_classified.csv` | Dataset (60k échantillons) |

---

## 🎓 **Concepts Implémentés**

✅ **Apprentissage Fédéré (FedAvg)**
- Agrégation des modèles locaux
- Distribution IID/non-IID des données
- Évaluation round par round

✅ **Blockchain**
- Hash SHA-256 des poids du modèle
- Proof of Work (mining)
- Validation de la chaîne
- Immutabilité garantie

✅ **Machine Learning**
- 4 modèles ML traditionnels
- 1 CNN 1D optimisé
- Preprocessing automatique
- Métriques complètes

✅ **Visualisation Web**
- Dashboard temps réel
- API RESTful
- Graphiques interactifs

---

## 🚀 **Prochaines Étapes**

1. **Visualiser le dashboard** : http://localhost:5000
2. **Explorer les données** : Voir les blocs blockchain et les rounds
3. **Modifier la configuration** : Éditer `federated_learning.py` pour changer le nombre de clients/rounds
4. **Tester avec vos données** : Remplacer `synthetic_or_data_classified.csv`

---

## 📧 **Besoin d'Aide ?**

- 📖 Consultez le `README.md` principal
- 🔍 Vérifiez les erreurs dans le terminal
- 🌐 Testez les endpoints API dans votre navigateur

---

## ✅ **Checklist de Démarrage**

- [x] Environnement virtuel créé
- [x] Dépendances installées (Flask, pandas, numpy, etc.)
- [x] Données de démonstration générées
- [x] Serveur web lancé
- [x] Dashboard accessible sur http://localhost:5000

---

<div align="center">

**🎉 Félicitations ! Votre projet est opérationnel ! 🎉**

Le dashboard visualise maintenant :
- 10 blocs blockchain
- 9 rounds d'apprentissage fédéré  
- Précision évoluant de 65% à 96%

</div>
