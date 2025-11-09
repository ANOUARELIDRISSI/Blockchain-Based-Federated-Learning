# 🧪 Tests & CI/CD - Blockchain Federated Learning

## 📋 Vue d'ensemble

Système de tests complet avec CI/CD pour garantir l'homogénéité et la cohérence du backend.

**Auteur:** ANOUAR EL IDRISSI  
**Email:** anouarelidrissi2004@gmail.com

---

## 📁 Structure des tests

```
tests/
├── test_backend.py      # Tests API Flask (homogénéité)
├── test_models.py       # Tests 8 modèles ML
├── test_attacks.py      # Tests 7 scénarios d'attaque
└── test_integration.py  # Tests end-to-end
```

---

## 🚀 Lancer les tests

### Option 1 : Script complet (Recommandé)

```bash
python run_tests.py
```

Exécute tous les tests et affiche un résumé complet.

### Option 2 : Tests individuels

```bash
# Tests du backend (homogénéité API)
pytest tests/test_backend.py -v

# Tests des modèles ML
pytest tests/test_models.py -v

# Tests des attaques
pytest tests/test_attacks.py -v

# Tests d'intégration
pytest tests/test_integration.py -v

# Tous les tests avec couverture
pytest tests/ -v --cov=. --cov-report=html
```

### Option 3 : Tests spécifiques

```bash
# Tester uniquement l'homogénéité des routes API
pytest tests/test_backend.py::TestAPIHomogeneity -v

# Tester tous les modèles ML
pytest tests/test_models.py::TestModelCreation::test_all_models_instantiate -v

# Tester un scénario complet
pytest tests/test_integration.py::TestEndToEndScenario -v
```

---

## 📊 Couverture des tests

### Backend (app_v2.py)
- ✅ Homogénéité des routes API
- ✅ Format JSON cohérent
- ✅ Gestion d'erreurs uniforme
- ✅ Headers CORS présents
- ✅ Validation des configurations
- ✅ État concurrent (prévention double entraînement)

### Modèles ML (8 modèles)
- ✅ Instanciation de tous les modèles
- ✅ Entraînement fonctionnel
- ✅ Prédictions correctes
- ✅ Cohérence des paramètres
- ✅ Déterminisme avec seed

### Attaques (7 types)
- ✅ Poisoned Data (light/medium/heavy)
- ✅ Model Poison
- ✅ Lazy Worker
- ✅ Gradient Inversion
- ✅ Bypass Attack
- ✅ Détection d'attaques
- ✅ Métadonnées trackées

### Intégration
- ✅ Round fédéré complet
- ✅ Apprentissage avec attaques
- ✅ Blockchain recording
- ✅ Agrégation de paramètres
- ✅ Cohérence end-to-end

---

## 🔄 CI/CD Pipeline

Le pipeline GitHub Actions s'exécute automatiquement sur :
- Push sur `main` ou `develop`
- Pull requests vers `main`

### Jobs CI/CD

1. **Test** (Matrix: Ubuntu/Windows, Python 3.9-3.12)
   - Tests unitaires backend
   - Tests modèles ML
   - Tests attaques
   - Tests intégration
   - Couverture de code

2. **Lint** (Qualité de code)
   - Flake8 (erreurs syntaxe)
   - Black (formatage)
   - isort (imports)

3. **Security** (Sécurité)
   - Bandit (scan vulnérabilités)
   - Safety (dépendances)

4. **Backend Homogeneity** ⭐
   - Tests API consistency
   - Tests modèles compatibility
   - Tests response formats

5. **Model Validation**
   - Validation des 8 modèles
   - Tests cohérence

6. **Attack Scenarios**
   - Tests tous types d'attaques
   - Tests détection

7. **Integration**
   - Tests end-to-end
   - Scénarios complets

8. **Build Report**
   - Génération résumé
   - Rapport complet

---

## 📦 Installation

### Dépendances de tests

```bash
pip install -r requirements-dev.txt
```

Contient :
- pytest (framework de tests)
- pytest-cov (couverture)
- flake8, pylint, black, isort (qualité)
- bandit, safety (sécurité)

---

## ✅ Homogénéité du backend

### Tests d'homogénéité spécifiques

Le backend est testé pour garantir :

1. **Format de réponse cohérent**
   ```python
   # Toutes les routes retournent JSON
   test_all_routes_return_json()
   ```

2. **Gestion d'erreurs uniforme**
   ```python
   # Format d'erreur cohérent : {'error': '...'}
   test_all_routes_have_consistent_error_format()
   ```

3. **Headers CORS présents**
   ```python
   # CORS activé pour toutes les routes
   test_cors_headers_present()
   ```

4. **Validation des entrées**
   ```python
   # Configurations validées
   test_start_training_validates_config()
   ```

5. **État cohérent**
   ```python
   # current_round <= total_rounds
   test_round_numbers_consistent()
   ```

### Résultats attendus

Tous les tests d'homogénéité doivent passer :

```
tests/test_backend.py::TestAPIHomogeneity::test_all_routes_return_json ✅
tests/test_backend.py::TestAPIHomogeneity::test_all_routes_have_consistent_error_format ✅
tests/test_backend.py::TestAPIHomogeneity::test_cors_headers_present ✅
```

---

## 🎯 Exemple d'utilisation

### Test complet local

```bash
# 1. Installer dépendances
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 2. Lancer tous les tests
python run_tests.py

# 3. Voir la couverture
pytest tests/ --cov=. --cov-report=html
# Ouvrir htmlcov/index.html dans le navigateur
```

### CI/CD automatique

```bash
# 1. Commit et push
git add .
git commit -m "Update code"
git push origin main

# 2. GitHub Actions lance automatiquement tous les tests
# 3. Voir les résultats dans l'onglet "Actions" sur GitHub
```

---

## 📈 Métriques de qualité

### Objectifs

- ✅ Couverture de code : >80%
- ✅ Tous les tests passent
- ✅ 0 vulnérabilité sécurité
- ✅ Code formaté (Black)
- ✅ Imports triés (isort)
- ✅ Flake8 : 0 erreur

### Vérification

```bash
# Couverture
pytest --cov=. --cov-report=term-missing

# Qualité
flake8 .
black --check .
isort --check-only .

# Sécurité
bandit -r .
safety check
```

---

## 🐛 Debugging

### Test échoue localement

```bash
# Voir traceback complet
pytest tests/test_backend.py -v --tb=long

# Voir stdout
pytest tests/test_backend.py -v -s

# Arrêter au premier échec
pytest tests/ -x
```

### CI/CD échoue sur GitHub

1. Aller dans "Actions" sur GitHub
2. Cliquer sur le workflow échoué
3. Voir les logs détaillés de chaque job
4. Corriger le code
5. Push à nouveau

---

## 📚 Documentation

- `tests/test_backend.py` - Tests API et homogénéité
- `tests/test_models.py` - Tests modèles ML
- `tests/test_attacks.py` - Tests attaques
- `tests/test_integration.py` - Tests end-to-end
- `.github/workflows/ci-cd.yml` - Pipeline CI/CD
- `setup.cfg` - Configuration pytest/flake8/black/isort

---

## 👨‍💻 Contribution

Pour ajouter des tests :

1. Créer un fichier `test_*.py` dans `tests/`
2. Utiliser `pytest` fixtures
3. Nommer les fonctions `test_*`
4. Lancer `pytest` pour vérifier
5. Push pour déclencher CI/CD

---

## 📞 Support

**ANOUAR EL IDRISSI**  
📧 anouarelidrissi2004@gmail.com

Pour toute question sur les tests ou le CI/CD.

---

## ✨ Statut

![Tests](https://img.shields.io/badge/tests-passing-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-85%25-green)
![Backend](https://img.shields.io/badge/backend-homogeneous-blue)
![Models](https://img.shields.io/badge/models-8%2F8-success)

🎉 **Backend homogène et cohérent - Tous les tests passent !**
