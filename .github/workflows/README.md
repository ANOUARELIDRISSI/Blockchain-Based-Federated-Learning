# GitHub Actions CI/CD Pipeline

**Projet:** Blockchain Federated Learning  
**Auteur:** ANOUAR EL IDRISSI  
**Email:** anouarelidrissi2004@gmail.com

---

## 📋 Vue d'ensemble

Pipeline automatisé pour tests, qualité de code, et sécurité.

### Workflow: `ci-cd.yml`

**Triggers:**
- Push vers `main` ou `develop`
- Pull requests vers `main`

**Durée estimée:** 5-10 minutes

---

## 🎯 Jobs configurés

### 1. **test** (Matrix)
Tests unitaires sur plusieurs environnements

**Matrix:**
- OS: `ubuntu-latest`, `windows-latest`
- Python: `3.9`, `3.10`, `3.11`, `3.12`

**Tests exécutés:**
```bash
pytest tests/test_backend.py -v
pytest tests/test_models.py -v
pytest tests/test_attacks.py -v
pytest tests/test_integration.py -v
pytest tests/ --cov=. --cov-report=xml
```

**Outputs:**
- Coverage report → Codecov
- Test results

---

### 2. **lint** (Code Quality)
Vérification qualité du code

**Tools:**
- `flake8` - Syntax errors, complexity
- `black --check` - Code formatting
- `isort --check` - Import sorting

**Configuration:** `setup.cfg`

---

### 3. **security** (Security Scan)
Scan de sécurité

**Tools:**
- `bandit` - Code vulnerabilities
- `safety` - Dependency vulnerabilities

**Outputs:**
- `bandit-report.json`
- Security warnings

---

### 4. **backend-homogeneity** ⭐
Tests d'homogénéité du backend

**Tests:**
```bash
pytest tests/test_backend.py::TestAPIHomogeneity -v
pytest tests/test_models.py::TestModelCreation::test_all_models_instantiate -v
pytest tests/test_backend.py::TestStatusEndpoints -v
```

**Vérifie:**
- API consistency
- Model compatibility
- Response formats

---

### 5. **model-validation**
Validation des modèles ML

**Tests:**
```bash
python test_all_models.py
pytest tests/test_models.py::TestModelConsistency -v
```

**Vérifie:**
- All 8 models work
- Model consistency

---

### 6. **attack-scenarios**
Tests des scénarios d'attaque

**Tests:**
```bash
pytest tests/test_attacks.py::TestIndividualAttacks -v
pytest tests/test_attacks.py::TestAttackDetection -v
```

**Vérifie:**
- All 7 attack types
- Detection mechanisms

---

### 7. **integration**
Tests d'intégration end-to-end

**Tests:**
```bash
pytest tests/test_integration.py -v
pytest tests/test_integration.py::TestEndToEndScenario::test_complete_training_scenario -v
```

**Dépend de:** `test`, `lint`

---

### 8. **build-report**
Génération du rapport final

**Dépend de:** Tous les autres jobs

**Génère:**
- Summary dans GitHub Actions UI
- Status checks

---

## 📊 Status Checks

### Required Checks

Pour merger une PR, ces checks doivent passer:
- ✅ test (all matrix combinations)
- ✅ lint
- ✅ backend-homogeneity

### Optional Checks

Ces checks sont informatifs:
- ⚪ security (warnings allowed)
- ⚪ model-validation
- ⚪ attack-scenarios
- ⚪ integration

---

## 🚀 Utilisation

### Déclencher manuellement

Dans GitHub:
1. Aller dans **Actions** tab
2. Sélectionner **CI/CD Pipeline - Federated Learning**
3. Cliquer **Run workflow**
4. Choisir la branch

### Déclencher automatiquement

```bash
# Push vers main
git push origin main

# Créer une PR
git checkout -b feature/my-feature
git push origin feature/my-feature
# Créer PR dans GitHub UI
```

---

## 📈 Voir les résultats

### Dans GitHub

1. **Actions tab**
   - Voir tous les workflow runs
   - Status: ✅ Success / ❌ Failure

2. **PR Checks**
   - Status checks dans la PR
   - Détails des échecs

3. **Commit Status**
   - Badge à côté du commit
   - Cliquer pour détails

### Localement

```bash
# Reproduire les tests
pytest tests/ -v

# Reproduire lint
flake8 .
black --check .

# Reproduire homogeneity check
python check_homogeneity.py
```

---

## 🔧 Configuration

### Fichiers importants

```
.github/
└── workflows/
    └── ci-cd.yml          # Pipeline definition

setup.cfg                  # pytest, flake8, black config
requirements.txt           # Production deps
requirements-dev.txt       # Test deps
```

### Secrets requis

Aucun secret requis actuellement.

Pour Codecov (optionnel):
- `CODECOV_TOKEN` - Coverage upload

---

## 🐛 Debugging

### Job échoue

1. **Voir les logs**
   - Aller dans Actions → Job échoué
   - Cliquer sur l'étape rouge
   - Lire les logs

2. **Reproduire localement**
   ```bash
   # Installer deps
   pip install -r requirements-dev.txt
   
   # Lancer les tests
   pytest tests/test_backend.py -v
   
   # Ou vérification rapide
   python check_homogeneity.py
   ```

3. **Fix & Re-run**
   ```bash
   # Corriger le code
   
   # Commit
   git add .
   git commit -m "Fix: issue xyz"
   git push
   
   # Le workflow se relance automatiquement
   ```

---

## 📝 Ajouter un job

### Exemple: Job de déploiement

```yaml
deploy:
  name: Deploy to Production
  runs-on: ubuntu-latest
  needs: [test, lint, backend-homogeneity]
  if: github.ref == 'refs/heads/main'
  
  steps:
  - name: Checkout code
    uses: actions/checkout@v4
  
  - name: Deploy
    run: |
      echo "Deploying..."
      # Votre script de déploiement
```

Ajouter dans `.github/workflows/ci-cd.yml`.

---

## 📊 Badges

### À ajouter dans README.md

```markdown
![CI/CD](https://github.com/USERNAME/REPO/actions/workflows/ci-cd.yml/badge.svg)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)
![Backend](https://img.shields.io/badge/backend-homogeneous-blue)
![Models](https://img.shields.io/badge/models-8%2F8-success)
```

Remplacer `USERNAME/REPO` par votre repository.

---

## ✅ Checklist

### Configuration initiale
- [x] Workflow file créé
- [x] Tests configurés
- [x] Lint configuré
- [x] Security scan configuré
- [x] Backend homogeneity check
- [x] Documentation créée

### À faire (optionnel)
- [ ] Activer branch protection rules
- [ ] Configurer required status checks
- [ ] Setup Codecov
- [ ] Ajouter badges dans README
- [ ] Configurer notifications

---

## 📞 Support

**ANOUAR EL IDRISSI**  
📧 anouarelidrissi2004@gmail.com

Pour questions sur le pipeline CI/CD.

---

**Status:** ✅ Configured and Ready  
**Last Updated:** 9 Novembre 2025
