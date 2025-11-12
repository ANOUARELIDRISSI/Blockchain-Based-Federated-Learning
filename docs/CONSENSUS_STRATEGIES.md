# 📚 Guide des Stratégies de Consensus

## Vue d'ensemble

Ce document décrit toutes les stratégies de consensus disponibles pour l'agrégation des modèles en apprentissage fédéré. Les stratégies sont classées par niveau de sécurité et cas d'usage.

---

## 🛡️ Stratégies de Sécurité Maximale

### 1. **Bulyan** (Ultra-Robuste) ⭐ RECOMMANDÉ
- **Niveau de sécurité**: ⭐⭐⭐⭐⭐ (Maximum)
- **Vitesse**: ⭐⭐ (Lente)
- **Tolérance Byzantine**: Jusqu'à 25% de workers malveillants

**Description**:
Combine deux techniques robustes en cascade :
1. **Multi-Krum** : Sélectionne n-f-2 modèles les plus cohérents (f = 25% workers)
2. **Trimmed Mean** : Applique une moyenne tronquée sur la sélection

**Utilisation**:
```python
consensus_strategy='bulyan'
```

**Cas d'usage**:
- Scénarios avec attaques coordonnées fortes
- Environnements hautement adversariaux
- Maximum de sécurité requis

---

### 2. **Krum** (Multi-Krum)
- **Niveau de sécurité**: ⭐⭐⭐⭐ (Très élevé)
- **Vitesse**: ⭐⭐⭐ (Moyenne)
- **Tolérance Byzantine**: Jusqu'à 20% de workers malveillants

**Description**:
Sélectionne les modèles en calculant les distances euclidiennes entre tous les paramètres. Exclut automatiquement les 20% de modèles les plus éloignés (outliers).

**Algorithme**:
```
Pour chaque modèle i:
  1. Calculer distances vers tous les autres modèles
  2. Trier les distances
  3. Score = somme des (n-f-2) plus petites distances
  4. Sélectionner les modèles avec les meilleurs scores
```

**Utilisation**:
```python
consensus_strategy='krum'
```

**Cas d'usage**:
- Attaques single/multiple
- Bon équilibre sécurité/vitesse
- Standard pour scénarios avec attaques

---

## ⚖️ Stratégies de Robustesse Équilibrée

### 3. **Geometric Median** (Médiane Géométrique)
- **Niveau de sécurité**: ⭐⭐⭐⭐ (Élevé)
- **Vitesse**: ⭐⭐ (Lente)
- **Robustesse**: Minimise la distance L2

**Description**:
Utilise l'algorithme de Weiszfeld pour approximer la médiane géométrique dans l'espace des paramètres. Plus robuste que la moyenne face aux déviations importantes.

**Algorithme**:
```
Initialiser: geo_median = mean(models)
Pour max_iter itérations:
  1. distances = ||model - geo_median|| pour chaque model
  2. weights = 1/distances (pondération inverse)
  3. geo_median = weighted_sum(models, weights)
  4. Arrêt si convergence
```

**Utilisation**:
```python
consensus_strategy='geometric_median'
```

**Cas d'usage**:
- Attaques avec grandes déviations de paramètres
- Besoin de robustesse statistique forte
- Alternative à Krum avec approche différente

---

### 4. **Trimmed Mean** (Moyenne Tronquée)
- **Niveau de sécurité**: ⭐⭐⭐ (Bon)
- **Vitesse**: ⭐⭐⭐⭐ (Rapide)
- **Robustesse**: Retire 10% d'extrêmes de chaque côté

**Description**:
Pour chaque paramètre individuellement, trie les valeurs et retire les 10% les plus basses et les 10% les plus hautes avant de calculer la moyenne.

**Algorithme**:
```
Pour chaque dimension de paramètre:
  1. Trier les valeurs de tous les workers
  2. Retirer 10% min et 10% max
  3. Moyenne des valeurs restantes
```

**Utilisation**:
```python
consensus_strategy='trimmed_mean'
```

**Cas d'usage**:
- Bon compromis vitesse/sécurité
- Attaques modérées
- Besoin de rapidité avec protection basique

---

### 5. **Norm Clipping** (Limitation de Norme)
- **Niveau de sécurité**: ⭐⭐⭐ (Bon)
- **Vitesse**: ⭐⭐⭐⭐ (Rapide)
- **Protection**: Contre les explosions de gradient

**Description**:
Calcule la norme de chaque modèle et clippe (limite) les modèles dont la norme dépasse 2x la médiane des normes.

**Algorithme**:
```
max_norm = median([||model|| for model in models]) * 2.0
Pour chaque modèle:
  Si ||model|| > max_norm:
    model = model * (max_norm / ||model||)
Retourner mean(clipped_models)
```

**Utilisation**:
```python
consensus_strategy='norm_clipping'
```

**Cas d'usage**:
- Protection contre gradient explosion attacks
- Attaques qui modifient massivement les poids
- Maintien de stabilité numérique

---

### 6. **Coordinate Median** (Médiane par Coordonnée)
- **Niveau de sécurité**: ⭐⭐⭐ (Bon)
- **Vitesse**: ⭐⭐⭐⭐ (Rapide)
- **Robustesse**: Dimension par dimension

**Description**:
Applique la médiane statistique sur chaque dimension de paramètre séparément (coordinate-wise).

**Algorithme**:
```
Pour chaque dimension i:
  aggregated[i] = median([model[i] for model in models])
```

**Utilisation**:
```python
consensus_strategy='coordinate_median'
```

**Cas d'usage**:
- Attaques ciblant des dimensions spécifiques
- Alternative rapide à geometric_median
- Robustesse modérée avec bonne vitesse

---

## ⚡ Stratégies Basées sur la Performance

### 7. **Weighted** (Pondéré par Précision)
- **Niveau de sécurité**: ⭐⭐ (Faible)
- **Vitesse**: ⭐⭐⭐⭐⭐ (Très rapide)
- **Récompense**: Workers avec haute précision

**Description**:
Pondère chaque modèle par sa précision de test. Les workers performants ont plus d'influence.

**Algorithme**:
```
weights = accuracies / sum(accuracies)
aggregated = weighted_average(models, weights)
```

**Utilisation**:
```python
consensus_strategy='weighted'
```

**Cas d'usage**:
- Environnement sans attaques
- Récompenser les bons workers
- ⚠️ VULNÉRABLE aux attaques sophistiquées qui simulent bonne précision

---

### 8. **Median** (Médiane Simple)
- **Niveau de sécurité**: ⭐⭐ (Faible-Moyen)
- **Vitesse**: ⭐⭐⭐⭐⭐ (Très rapide)
- **Robustesse**: Basique aux outliers

**Description**:
Calcule simplement la médiane de tous les modèles. Équivalent à `coordinate_median`.

**Utilisation**:
```python
consensus_strategy='median'
```

**Cas d'usage**:
- Attaques légères
- Besoin de vitesse avec protection minimale
- Alternative rapide à weighted

---

## 🚀 Stratégie Simple et Rapide

### 9. **Majority / FedAvg** (Moyenne Simple)
- **Niveau de sécurité**: ⭐ (Aucune)
- **Vitesse**: ⭐⭐⭐⭐⭐ (Maximum)
- **Protection**: Aucune

**Description**:
Simple moyenne arithmétique de tous les modèles. Aucune protection contre les attaques.

**Algorithme**:
```
aggregated = mean(models)
```

**Utilisation**:
```python
consensus_strategy='majority'  # ou 'fedavg'
```

**Cas d'usage**:
- ✅ UNIQUEMENT sans attaques (attack_scenario='none')
- Tests de performance rapides
- Baseline pour comparaison

---

## 📊 Tableau Comparatif

| Stratégie | Sécurité | Vitesse | Tolérance Byzantine | Recommandé pour |
|-----------|----------|---------|---------------------|-----------------|
| **Bulyan** | ⭐⭐⭐⭐⭐ | ⭐⭐ | 25% | Attaques coordonnées fortes |
| **Krum** | ⭐⭐⭐⭐ | ⭐⭐⭐ | 20% | Scénarios avec attaques standard |
| **Geometric Median** | ⭐⭐⭐⭐ | ⭐⭐ | N/A | Grandes déviations |
| **Trimmed Mean** | ⭐⭐⭐ | ⭐⭐⭐⭐ | N/A | Compromis vitesse/sécurité |
| **Norm Clipping** | ⭐⭐⭐ | ⭐⭐⭐⭐ | N/A | Gradient explosions |
| **Coordinate Median** | ⭐⭐⭐ | ⭐⭐⭐⭐ | N/A | Attaques par dimension |
| **Weighted** | ⭐⭐ | ⭐⭐⭐⭐⭐ | 0% | Sans attaques |
| **Median** | ⭐⭐ | ⭐⭐⭐⭐⭐ | N/A | Attaques légères |
| **Majority/FedAvg** | ⭐ | ⭐⭐⭐⭐⭐ | 0% | Uniquement sans attaques |

---

## 🎯 Guide de Sélection

### Choisir selon le scénario d'attaque :

**Sans attaque (`none`):**
```python
consensus_strategy='majority'  # Plus rapide
```

**Single Attacker (`single_attacker`):**
```python
consensus_strategy='krum'  # Bon équilibre
```

**Multiple Attackers (`multiple_attackers`, `random_attacks`):**
```python
consensus_strategy='krum'  # ou 'geometric_median'
```

**Coordinated Attack (`coordinated_attack`):**
```python
consensus_strategy='bulyan'  # Sécurité maximale
```

**Diverse Attacks (`diverse_attacks`):**
```python
consensus_strategy='bulyan'  # ou 'krum'
```

---

## 🔧 Synchronisation des Données

Toutes les stratégies utilisent un **verrou de synchronisation thread-safe** (`_file_lock`) pour garantir que :
- ✅ Les calculs de consensus sont atomiques
- ✅ Les écritures de fichiers sont synchrones
- ✅ Les données temps réel sont cohérentes
- ✅ Pas de race conditions entre rounds

**Implémentation:**
```python
with _file_lock:
    with open(REALTIME_FILE, 'w') as f:
        json.dump(realtime_data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())  # Force write to disk
```

---

## 📈 Tests Recommandés

Pour comparer les stratégies, lancez avec différentes configurations :

```bash
# Test 1: Sans attaque - baseline
python app_v2.py
# Dashboard: consensus='majority', attack='none'

# Test 2: Attaque simple - robustesse basique
python app_v2.py
# Dashboard: consensus='krum', attack='single_attacker'

# Test 3: Attaques multiples - robustesse avancée
python app_v2.py
# Dashboard: consensus='bulyan', attack='multiple_attackers'

# Test 4: Comparaison vitesse/sécurité
python app_v2.py
# Dashboard: tester chaque stratégie avec 'diverse_attacks' et 7 workers
```

---

## 🆕 Nouvelles Fonctionnalités

### Bouton "Reset Cache"
- Efface tous les fichiers de progression (realtime, fl_progress, blockchain)
- Réinitialise l'état de training
- Permet de relancer des tests proprement

### Interface Améliorée
- Dropdown organisé par catégories de sécurité
- Descriptions dynamiques au survol
- Icônes visuelles pour identification rapide

---

## 📝 Notes Techniques

1. **Complexité algorithmique:**
   - Majority/Median: O(n)
   - Krum: O(n²)
   - Bulyan: O(n²) + O(n log n)
   - Geometric Median: O(k·n) où k = nb d'itérations

2. **Mémoire:**
   - Toutes les stratégies: O(n·d) où d = dimension du modèle
   - Krum/Bulyan: O(n²) supplémentaire pour distances

3. **Garanties:**
   - Byzantine fault tolerance pour Krum/Bulyan
   - Robustesse statistique pour Median/Trimmed Mean
   - Aucune garantie pour Majority/Weighted

---

**Dernière mise à jour**: Décembre 2024
**Total de stratégies**: 9 (6 originales + 4 nouvelles)
