# 🔄 Guide de Rotation des Données

## Vue d'ensemble

La fonctionnalité de **rotation de données** permet de **changer dynamiquement la distribution des données** entre les workers **à chaque round d'entraînement**. Contrairement à la redistribution (qui ne s'active que pour les workers bloqués), la rotation se produit **systématiquement à chaque round**.

## 🎯 Différence : Rotation vs Redistribution

| Aspect | **Rotation** 🔄 | **Redistribution** 📦 |
|--------|----------------|----------------------|
| **Déclenchement** | À chaque round (automatique) | Uniquement quand worker bloqué |
| **Cible** | Tous les workers actifs | Seulement workers bloqués |
| **Objectif** | Diversité, équité, robustesse | Récupérer données malicieuses |
| **Permanence** | Temporaire (change chaque round) | Permanent (une fois transféré) |
| **Usage** | Exploration, fairness | Sécurité, pénalités |

## 📊 Les 4 Stratégies de Rotation

### 1. **None** (Pas de rotation) - Par défaut
- **Comportement** : Les données **restent fixes** pour chaque worker
- **Round 1** : W1 a données A, W2 a données B, W3 a données C
- **Round 2** : W1 a données A, W2 a données B, W3 a données C
- **Round 3** : W1 a données A, W2 a données B, W3 a données C
- **Utilisation** : Apprentissage fédéré classique, chaque worker devient expert sur ses données
- **Avantages** : 
  - Simplicité
  - Cohérence
  - Pas de surcharge de transfert
- **Inconvénients** :
  - Pas d'exploration de diversité
  - Risque de sur-spécialisation

### 2. **Circular** (Rotation circulaire)
- **Comportement** : Chaque worker reçoit les données du worker **précédent**
- **Round 1** : W1 a données A, W2 a données B, W3 a données C
- **Round 2** : W1 a données C, W2 a données A, W3 a données B (rotation →)
- **Round 3** : W1 a données B, W2 a données C, W3 a données A (rotation →)
- **Formule** : `Worker i reçoit données de Worker (i-1) % N`
- **Utilisation** : Garantir que chaque worker explore **toutes les données** sur N rounds
- **Avantages** :
  - Équité garantie (chaque worker voit tout)
  - Prévisible et déterministe
  - Évite la sur-spécialisation
- **Inconvénients** :
  - Peut nécessiter plusieurs rounds pour convergence
  - Ordre fixe (moins de randomness)

### 3. **Random** (Mélange aléatoire)
- **Comportement** : Les données sont **redistribuées aléatoirement** entre tous les workers
- **Round 1** : W1 a données A, W2 a données B, W3 a données C
- **Round 2** : W1 a données B, W2 a données C, W3 a données A (aléatoire)
- **Round 3** : W1 a données C, W2 a données A, W3 a données B (aléatoire)
- **Formule** : `permutation = np.random.permutation(num_workers)`
- **Utilisation** : Maximiser l'exploration, éviter patterns d'attaque prévisibles
- **Avantages** :
  - Exploration maximale
  - Imprévisible pour attaquants
  - Robustesse élevée
- **Inconvénients** :
  - Non-déterministe (résultats peuvent varier)
  - Peut ralentir convergence

### 4. **Swap Pairs** (Échange par paires)
- **Comportement** : Les workers **échangent leurs données par paires**
- **Round 1** : W1 a données A, W2 a données B, W3 a données C, W4 a données D
- **Round 2** : W1 a données B, W2 a données A, W3 a données D, W4 a données C (paires échangées)
- **Round 3** : W1 a données A, W2 a données B, W3 a données C, W4 a données D (retour initial)
- **Formule** : `Worker i ↔ Worker i+1` (pour i pair)
- **Utilisation** : Équilibre entre stabilité et exploration
- **Avantages** :
  - Exploration modérée
  - Stable et prévisible
  - Converge plus vite que random
- **Inconvénients** :
  - Worker impair (si nombre impair) garde ses données
  - Exploration limitée (seulement 2 partitions)

## 🧪 Comment Tester la Rotation

### Étape 1 : Lancer le Dashboard
```bash
cd "e:\BlockChain Federated learning"
venv\Scripts\activate
python app_v2.py
```

### Étape 2 : Configuration de l'Entraînement
1. Ouvrez : `http://localhost:5000`
2. Configurez :
   - **Number of Clients** : 4-7 (pour voir la rotation)
   - **Number of Rounds** : 5-8 (pour voir plusieurs rotations)
   - **Data Rotation Strategy** : Sélectionnez une stratégie ('circular', 'random', 'swap_pairs')
   - **Attack Scenario** : Optionnel (peut rester 'none')

### Étape 3 : Observer la Rotation
Pendant l'entraînement, dans la **console du serveur** :

```
🔄 ROTATION DES DONNÉES - Round 2
──────────────────────────────────────────────────────────────────────
📋 Stratégie: CIRCULAR
→ Worker 1 ← données de Worker 4 (12000 échantillons)
→ Worker 2 ← données de Worker 1 (12000 échantillons)
→ Worker 3 ← données de Worker 2 (12000 échantillons)
→ Worker 4 ← données de Worker 3 (12000 échantillons)
──────────────────────────────────────────────────────────────────────
✅ Rotation terminée: 4 transferts effectués
```

### Étape 4 : Vérifier les Résultats
À la fin, dans la console :

```
🔄 RÉSUMÉ DES ROTATIONS DE DONNÉES:
   Rounds avec rotation: 7
   Nombre total de transferts: 28
   Stratégie utilisée: CIRCULAR
   Note: Les données changent de worker à chaque round
```

Dans le fichier `outputs/federated/fl_progress.json` :
```json
{
  "rotation_history": [
    {
      "round": 2,
      "from_worker": 4,
      "to_worker": 1,
      "samples": 12000,
      "strategy": "circular"
    },
    ...
  ],
  "rotation_strategy": "circular"
}
```

## 📈 Scénarios de Test Recommandés

### Scénario 1 : Test Circular (Équité garantie)
- **Configuration** : 4 workers, 8 rounds, Circular, No attack
- **Attendu** : Après 4 rounds, chaque worker a vu toutes les données
- **Vérification** : Tous les workers devraient avoir des performances similaires

### Scénario 2 : Test Random (Robustesse maximale)
- **Configuration** : 5 workers, 6 rounds, Random, Diverse attacks
- **Attendu** : Mélange aléatoire empêche les attaquants de cibler des données spécifiques
- **Vérification** : Les attaques devraient être moins efficaces qu'avec 'none'

### Scénario 3 : Test Swap Pairs (Stabilité)
- **Configuration** : 6 workers, 5 rounds, Swap Pairs, No attack
- **Attendu** : Convergence plus rapide qu'avec Random
- **Vérification** : Précision augmente régulièrement, moins de variance

### Scénario 4 : Comparaison des Stratégies
Lancer 4 entraînements **identiques** sauf la stratégie de rotation :
1. **None** (baseline)
2. **Circular**
3. **Random**
4. **Swap Pairs**

Comparer :
- Précision finale
- Temps de convergence (quel round atteint 95%+)
- Variance entre workers
- Robustesse aux attaques (si scénario d'attaque activé)

## 🔍 Indicateurs Clés à Observer

### 1. **Nombre de Transferts par Round**
- **Formule** : `nombre_de_workers` (tous reçoivent de nouvelles données)
- **Exemple** : 5 workers → 5 transferts par round avec rotation

### 2. **Convergence**
- **None** : Convergence rapide mais sur-spécialisation
- **Circular** : Convergence modérée, exploration complète
- **Random** : Convergence plus lente, robustesse élevée
- **Swap Pairs** : Équilibre convergence/exploration

### 3. **Fairness (Équité)**
- Mesurer la variance de performance entre workers
- **Circular** devrait avoir la variance la plus faible (tous voient tout)

### 4. **Impact sur Attaques**
- Rotation rend les attaques **moins efficaces** car :
  - Données changent chaque round
  - Attaquant ne peut pas cibler partition spécifique
  - Dilution de l'impact malicieux

## 🛠️ Dépannage

### Problème : "Rotation ne se déclenche pas"
**Causes possibles** :
- Stratégie = 'none' (par défaut)
- Round 1 (rotation commence au round 2)

**Solution** :
- Sélectionner 'circular', 'random', ou 'swap_pairs'
- Augmenter nombre de rounds (≥ 3)

### Problème : "Précision diminue avec rotation"
**Cause** : Normal, surtout avec 'random'

**Explication** : 
- Rotation introduit de la variabilité
- Chaque worker doit s'adapter à de nouvelles données
- Peut nécessiter plus de rounds pour converger

**Solution** :
- Augmenter nombre de rounds (8-10)
- Utiliser 'circular' ou 'swap_pairs' pour plus de stabilité
- Accepter un léger trade-off précision vs équité

### Problème : "Swap_pairs - Worker impair ne change pas"
**Cause** : Nombre impair de workers (ex: 5)

**Comportement** :
- Workers 1↔2, 3↔4 échangent
- Worker 5 garde ses données

**Solution** :
- Utiliser nombre pair de workers (4, 6, 8)
- Ou choisir 'circular'/'random' pour inclure tous

## 🎓 Comprendre les Résultats

### Impact sur la Précision
**Circular** :
- ✅ Améliore fairness (tous les workers voient tout)
- ✅ Réduit variance entre workers
- ⚠️ Peut nécessiter plus de rounds

**Random** :
- ✅ Robustesse maximale aux attaques
- ✅ Exploration maximale
- ⚠️ Convergence plus lente
- ⚠️ Variance plus élevée

**Swap Pairs** :
- ✅ Bon compromis stabilité/exploration
- ✅ Convergence raisonnable
- ⚠️ Exploration limitée (seulement 2 partitions)

### Impact sur l'Équité
La rotation **améliore l'équité** car :
- Chaque worker accède à différentes données
- Évite qu'un worker soit désavantagé par sa partition initiale
- Réduit le biais de distribution

### Impact sur la Sécurité
La rotation **améliore la sécurité** car :
- Attaquant ne peut pas cibler partition spécifique
- Impact malicieux est dilué sur plusieurs rounds
- Plus difficile de coordonner attaques

## ⚙️ Combinaison : Rotation + Redistribution

Vous pouvez **combiner les deux** :

1. **Rotation** : Change données à chaque round (tous les workers)
2. **Redistribution** : Récupère données des workers bloqués

**Exemple** :
- Round 1 : Distribution initiale
- Round 2 : **Rotation circular** → Worker 1 reçoit données de Worker 4
- Round 3 : Worker 2 détecté et bloqué → **Redistribution** de ses données
- Round 4 : **Rotation circular** continue avec workers restants

**Configuration** :
```javascript
{
  rotation_strategy: 'circular',
  redistribution_strategy: 'honest_only'
}
```

**Résultat** :
- Équité maintenue par rotation
- Sécurité assurée par redistribution

## 📊 Cas d'Usage Recommandés

### Utiliser **None** quand :
- ✅ Apprentissage fédéré classique
- ✅ Données déjà bien distribuées
- ✅ Performance maximale requise

### Utiliser **Circular** quand :
- ✅ Équité est prioritaire
- ✅ Vous voulez que chaque worker voie toutes les données
- ✅ Éviter sur-spécialisation

### Utiliser **Random** quand :
- ✅ Robustesse aux attaques est critique
- ✅ Exploration maximale nécessaire
- ✅ Variance entre workers à réduire

### Utiliser **Swap Pairs** quand :
- ✅ Compromis stabilité/exploration
- ✅ Convergence rapide souhaitée
- ✅ Nombre pair de workers

## 🚀 Prochaines Étapes

1. **Expérimentez** avec chaque stratégie
2. **Comparez** les résultats (précision, temps, fairness)
3. **Testez** avec attaques pour voir l'impact sur robustesse
4. **Documentez** vos observations
5. **Choisissez** la stratégie adaptée à votre cas d'usage

## 📚 Références

- **REDISTRIBUTION_GUIDE.md** : Redistribution pour workers bloqués
- **PENALTIES_GUIDE.md** : Système de pénalités
- **DIVERSE_ATTACKS_GUIDE.md** : Tests d'attaques
- **DATA_SECURITY.md** : Sécurité des données

---

**Bonne expérimentation avec la rotation de données ! 🔄🎉**
