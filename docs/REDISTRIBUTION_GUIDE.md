# 📦 Guide de Redistribution de Données

## Vue d'ensemble

La fonctionnalité de **redistribution de données** permet de redistribuer automatiquement les données des workers bloqués vers les workers actifs lors des rounds suivants. Cette fonctionnalité garantit que les données ne sont pas perdues même si des workers sont pénalisés et bloqués.

## 🎯 Quand la redistribution se déclenche-t-elle ?

La redistribution de données se produit automatiquement lorsque :

1. **Un ou plusieurs workers sont bloqués** (score de réputation ≤ 30)
2. **Le round actuel est > 1** (pas de redistribution au premier round)
3. **Il existe des workers actifs** pour recevoir les données

## 📊 Les 3 Stratégies de Redistribution

### 1. **All Active Workers** (Tous les workers actifs)
- **Stratégie par défaut**
- Redistribue les données à **tous les workers non-bloqués**
- **Utilisation** : Maximise l'utilisation des ressources disponibles
- **Avantage** : Distribution équitable, tous les workers participent
- **Inconvénient** : Peut inclure des workers suspicieux (qui n'ont pas encore été bloqués)

### 2. **Honest Workers Only** (Workers honnêtes uniquement)
- Redistribue uniquement aux workers qui **n'ont jamais été pénalisés**
- **Utilisation** : Sécurité maximale, évite les workers suspicieux
- **Avantage** : Garantit que les données vont uniquement à des workers de confiance
- **Inconvénient** : Si beaucoup de workers sont pénalisés, il peut y avoir peu de récipiendaires

### 3. **Best Performers** (Top 50% des performers)
- Redistribue aux **50% des workers actifs avec les meilleurs scores de réputation**
- **Utilisation** : Équilibre entre sécurité et utilisation des ressources
- **Avantage** : Priorise les workers performants tout en maintenant une distribution raisonnable
- **Inconvénient** : Les workers avec des scores moyens sont exclus

## 🧪 Comment Tester la Redistribution

### Étape 1 : Lancer le Dashboard
```bash
cd "e:\BlockChain Federated learning"
venv\Scripts\activate
python app_v2.py
```

### Étape 2 : Configuration de l'Entraînement
1. Ouvrez le dashboard : `http://localhost:5000`
2. Configurez les paramètres :
   - **Number of Clients** : 7 (recommandé pour voir la diversité)
   - **Number of Rounds** : 8 (suffisant pour voir plusieurs redistributions)
   - **Attack Scenario** : Sélectionnez **"Diverse Attacks (8 types)"**
   - **Redistribution Strategy** : Choisissez l'une des 3 stratégies

### Étape 3 : Observer la Redistribution
Pendant l'entraînement, observez :

1. **Console du serveur** :
   - Messages de détection d'attaques
   - Pénalités appliquées
   - **Messages de redistribution** : `"📦 Redistributing data from blocked worker X to active workers..."`
   - **Résumé de redistribution** à la fin

2. **Dashboard** :
   - Section "Worker Penalties" : Voir les workers bloqués (icône 🚫)
   - Section "Critical Alerts" : Workers avec score ≤ 30

### Étape 4 : Vérifier les Résultats
À la fin de l'entraînement, vérifiez :

1. **Console - Résumé de Redistribution** :
```
📦 RÉSUMÉ DE LA REDISTRIBUTION DE DONNÉES:
   Workers bloqués: 3 (1, 3, 5)
   Workers récipiendaires: 4 (0, 2, 4, 6)
   Total d'échantillons redistribués: 15000
   Nombre de transferts: 12
   Stratégie utilisée: ALL
```

2. **Fichier JSON** (`outputs/federated/fl_progress.json`) :
```json
{
  "redistribution_history": [
    {
      "from_worker": 1,
      "to_worker": 0,
      "samples": 1250,
      "strategy": "all",
      "round": 2
    },
    ...
  ],
  "redistribution_strategy": "all"
}
```

## 📈 Scénarios de Test Recommandés

### Scénario 1 : Test de la Stratégie "All"
- **Configuration** : 7 clients, 8 rounds, Diverse Attacks, Strategy = All
- **Attendu** : Données redistribuées équitablement à tous les workers actifs
- **Vérification** : Chaque worker actif devrait recevoir environ le même nombre d'échantillons

### Scénario 2 : Test de la Stratégie "Honest Only"
- **Configuration** : 7 clients, 8 rounds, Diverse Attacks, Strategy = Honest Only
- **Attendu** : Seuls les workers sans pénalités reçoivent des données
- **Vérification** : Vérifier dans `redistribution_history` que les `to_worker` n'ont jamais été pénalisés

### Scénario 3 : Test de la Stratégie "Best Performers"
- **Configuration** : 7 clients, 8 rounds, Diverse Attacks, Strategy = Best Performers
- **Attendu** : Les 50% des workers avec les meilleurs scores reçoivent des données
- **Vérification** : Vérifier que les `to_worker` ont les meilleurs scores de réputation

### Scénario 4 : Comparaison des Stratégies
1. Lancer 3 entraînements avec les mêmes paramètres mais stratégies différentes
2. Comparer :
   - Nombre de transferts
   - Distribution des échantillons
   - Précision finale du modèle global
   - Temps d'entraînement

## 🔍 Indicateurs Clés à Observer

### 1. **Nombre de Workers Bloqués**
- Plus il y a de workers bloqués, plus la redistribution est active
- Attendu : 2-4 workers bloqués sur 7 avec "Diverse Attacks"

### 2. **Échantillons Redistribués**
- Dépend de la quantité de données détenue par les workers bloqués
- Exemple : Si un worker a 5000 échantillons et est bloqué, ces 5000 échantillons sont redistribués

### 3. **Nombre de Transferts**
- Calculé comme : `nombre_de_workers_bloqués × nombre_de_récipiendaires × nombre_de_rounds_après_blocage`
- Exemple : 2 bloqués, 5 récipiendaires, 3 rounds après blocage = 30 transferts

### 4. **Équité de Distribution**
- Avec "All" : Chaque worker actif devrait recevoir environ le même nombre d'échantillons
- Avec "Honest Only" : Distribution concentrée sur moins de workers
- Avec "Best Performers" : Distribution sur 50% des workers

## 🛠️ Dépannage

### Problème : Aucune redistribution ne se produit
**Causes possibles** :
- Aucun worker n'est bloqué (score > 30 pour tous)
- Le round actuel est 1 (redistribution démarre au round 2)
- Tous les workers sont bloqués (pas de récipiendaires)

**Solution** :
- Utiliser "Diverse Attacks" avec 7 workers pour garantir des blocages
- Augmenter le nombre de rounds (≥ 5)

### Problème : Erreur "No eligible workers"
**Cause** : Avec "Honest Only", aucun worker n'a un historique propre

**Solution** :
- Utiliser "All" ou "Best Performers" à la place
- Réduire l'intensité des attaques

### Problème : Distribution inégale
**Cause** : Normal avec "Best Performers" et "Honest Only"

**Explication** : Ces stratégies privilégient certains workers, créant une distribution intentionnellement inégale

## 📝 Exemples de Logs de Console

### Redistribution réussie
```
Round 3/8 - Redistributing data...
📦 Redistributing data from blocked worker 1 to active workers...
   Strategy: ALL
   Active workers: [0, 2, 4, 5, 6]
   Samples to redistribute: 5000
   Samples per worker: 1000
   ✓ Worker 0 received 1000 samples
   ✓ Worker 2 received 1000 samples
   ✓ Worker 4 received 1000 samples
   ✓ Worker 5 received 1000 samples
   ✓ Worker 6 received 1000 samples
```

### Aucune redistribution nécessaire
```
Round 2/8 - No blocked workers, skipping redistribution
```

## 🎓 Comprendre les Résultats

### Impact sur la Précision
- La redistribution **peut améliorer** la précision finale :
  - Données malicieuses sont retirées de l'entraînement
  - Workers honnêtes ont plus de données pour s'entraîner
  
- **Ou** peut la **diminuer** légèrement :
  - Perte de diversité si trop de workers sont bloqués
  - Concentration des données sur moins de workers

### Impact sur la Sécurité
- **"Honest Only"** : Sécurité maximale, risque minimal de contamination
- **"Best Performers"** : Bon compromis sécurité/performance
- **"All"** : Maximise l'utilisation des ressources, sécurité modérée

### Impact sur l'Équité
- La redistribution peut créer un **déséquilibre** dans la distribution des données
- Les workers qui reçoivent plus de données peuvent avoir un impact plus important sur le modèle global
- À surveiller : Vérifier que le modèle ne devient pas biaisé vers certains workers

## 🚀 Prochaines Étapes

1. **Expérimentez avec différentes stratégies** pour voir leur impact
2. **Comparez les résultats** en termes de précision, sécurité, et équité
3. **Documentez vos observations** pour comprendre quelle stratégie convient à votre cas d'usage
4. **Testez avec différents scénarios d'attaques** pour voir la robustesse du système

## 📚 Références

- **PENALTIES_GUIDE.md** : Comprendre le système de pénalités
- **DIVERSE_ATTACKS_GUIDE.md** : Tester différents types d'attaques
- **ATTACK_DETECTION.md** : Méthodes de détection des attaques
- **DATA_SECURITY.md** : Sécurité des données dans l'apprentissage fédéré

---

**Bonne expérimentation avec la redistribution de données ! 🎉**
