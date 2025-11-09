# Guide de Contribution

Merci de votre intérêt pour contribuer à ce projet ! 🎉

## 📋 Comment Contribuer

### 1. Fork & Clone

```bash
# Fork le projet sur GitHub, puis :
git clone https://github.com/votre-username/blockchain-federated-learning.git
cd blockchain-federated-learning
```

### 2. Créer une Branche

```bash
git checkout -b feature/ma-nouvelle-fonctionnalite
```

### 3. Setup Environnement

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 4. Développer

- Suivre les conventions de code (PEP 8)
- Ajouter des tests si applicable
- Commenter le code en français
- Mettre à jour la documentation

### 5. Tester

```bash
# Test de compatibilité des modèles
python test_all_models.py

# Lancer le serveur de test
python app_v2.py
```

### 6. Commit & Push

```bash
git add .
git commit -m "feat: Ajout de ma nouvelle fonctionnalité"
git push origin feature/ma-nouvelle-fonctionnalite
```

### 7. Pull Request

Ouvrir une PR sur GitHub avec :
- Description claire de la fonctionnalité
- Captures d'écran si UI
- Tests effectués
- Référence aux issues

---

## 🎯 Domaines de Contribution

### 🚀 Fonctionnalités Souhaitées

- [ ] Support de nouveaux modèles ML (XGBoost, LightGBM)
- [ ] Differential Privacy
- [ ] Secure Aggregation
- [ ] Dashboard React/Vue.js
- [ ] API GraphQL
- [ ] Support GPU
- [ ] Compression de communication
- [ ] FedProx, FedBN algorithms

### 🐛 Bugs Connus

- [ ] Optimisation de la vitesse d'agrégation
- [ ] Gestion mémoire pour 100+ workers
- [ ] Validation blockchain parallélisée

### 📚 Documentation

- [ ] Tutoriels vidéo
- [ ] Traductions (EN, ES, AR)
- [ ] Exemples supplémentaires
- [ ] API documentation

---

## 📝 Conventions de Code

### Python (PEP 8)

```python
# ✅ Bon
def calculate_accuracy(predictions, labels):
    """
    Calcule la précision de classification
    
    Args:
        predictions: Prédictions du modèle
        labels: Labels réels
        
    Returns:
        float: Précision entre 0 et 1
    """
    correct = sum(p == l for p, l in zip(predictions, labels))
    return correct / len(labels)

# ❌ Mauvais
def calc_acc(p,l):
    return sum([1 for i in range(len(p)) if p[i]==l[i]])/len(p)
```

### Commits (Conventional Commits)

```bash
feat: Ajout du modèle XGBoost
fix: Correction du calcul de médiane
docs: Mise à jour du README
test: Ajout de tests pour ensemble learning
refactor: Restructuration du code d'agrégation
perf: Optimisation de la validation blockchain
```

---

## 🧪 Tests

### Tests Unitaires

```python
# test_aggregation.py
import numpy as np
from federated_learning_ml import aggregate_average

def test_average_aggregation():
    params1 = np.array([1.0, 2.0, 3.0])
    params2 = np.array([2.0, 3.0, 4.0])
    
    result = aggregate_average([params1, params2], [10, 10])
    expected = np.array([1.5, 2.5, 3.5])
    
    assert np.allclose(result, expected)
```

### Tests d'Intégration

```python
# test_training.py
def test_full_training_pipeline():
    fl_server = FederatedMLServer(
        model_type='random_forest',
        num_workers=3,
        num_rounds=2
    )
    fl_server.train()
    
    assert fl_server.global_accuracy > 0.9
```

---

## 📧 Contact

**ANOUAR EL IDRISSI**  
📧 [anouarelidrissi2004@gmail.com](mailto:anouarelidrissi2004@gmail.com)

Pour questions, suggestions, ou collaborations !

---

## 🙏 Merci !

Chaque contribution, petite ou grande, est appréciée ! 🌟
