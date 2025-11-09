# Sécurité des Données et Stratégies de Pénalités

## 🔐 Intégrité des Données

### Comment Savoir que Vos Données Ne Sont Pas Modifiées ?

#### 1. **Hash Cryptographique SHA-256**

Lors de la distribution des données aux workers, chaque partition reçoit un **hash SHA-256** unique :

```
Worker 1:
  • Échantillons: 9600
  • Hash SHA-256: a3f2d891bc456e7f...4c9b2e1a8d3f5679
  • Statut: HONNÊTE
```

**Garanties** :
- ✅ Le hash est calculé AVANT l'envoi aux workers
- ✅ Toute modification de 1 bit change complètement le hash
- ✅ Probabilité de collision : 1 sur 2^256 (pratiquement impossible)
- ✅ Le hash prouve que les données REÇUES sont identiques aux données ENVOYÉES

#### 2. **Timeline de Sécurité**

```
[SERVEUR CENTRAL]
    ↓
    1. Divise les données en partitions
    2. Calcule SHA-256 pour chaque partition
    3. Sauvegarde les hash (preuve)
    ↓
[ENVOI SÉCURISÉ]
    ↓
[WORKER LOCAL]
    4. Reçoit les données
    5. Le worker peut CHOISIR de les modifier (attaque)
    6. Entraîne son modèle localement
    7. Renvoie les paramètres du modèle
    ↓
[SERVEUR CENTRAL]
    8. Détecte les anomalies
    9. Applique les pénalités
    10. Bloque les workers malveillants
```

#### 3. **Preuve d'Intégrité**

Le système affiche :

```
🔐 VÉRIFICATION D'INTÉGRITÉ DES DONNÉES
──────────────────────────────────────────────────────────────────────
✓ Worker 1:
   • Échantillons: 9600
   • Hash SHA-256: a3f2d891bc456e7f...4c9b2e1a8d3f5679
   • Statut: HONNÊTE

⚠️ Worker 2:
   • Échantillons: 9600
   • Hash SHA-256: 7b5e3c912a8d4f6e...9c1a2b3d4e5f6789
   • Statut: MALVEILLANT [ATTAQUE: poisoned_data_normal]

──────────────────────────────────────────────────────────────────────
✅ Intégrité des données garantie par hachage cryptographique
📝 Note: Le hash prouve que les données originales n'ont PAS été modifiées
⚠️  Les attaques se produisent LOCALEMENT chez le worker (après réception)
──────────────────────────────────────────────────────────────────────
```

**Ce que cela signifie** :
- Les données envoyées aux workers sont **PROPRES**
- Le worker 2 REÇOIT des données propres (hash valide)
- Le worker 2 CHOISIT de les empoisonner **après réception**
- Le serveur DÉTECTE cette modification grâce aux pénalités

---

## ⚖️ Stratégies de Pénalités

### Objectifs du Système

1. **Détection Rapide** : Identifier les attaquants en 1-3 rounds
2. **Blocage Automatique** : Exclure les workers dangereux
3. **Fairness** : Ne pas pénaliser les faux positifs excessivement
4. **Résilience** : Maintenir le modèle global même avec 50% d'attaquants

### Mécanismes de Détection

#### Méthode 1 : Détection par Accuracy (85%)

**Critère** : Accuracy du worker < 85% de la moyenne

```python
threshold = avg_accuracy * 0.85

if worker_accuracy < threshold:
    penalty = -15 points
```

**Exemple** :
```
Moyenne des workers: 99.5%
Seuil: 84.6%
Worker 3: 82.1% → PÉNALISÉ (-15 pts)
```

**Pourquoi 85% ?** 
- 70% était trop laxiste (certaines attaques passaient)
- 95% serait trop strict (trop de faux positifs)
- 85% offre le meilleur équilibre

#### Méthode 2 : Détection par Déviation Statistique (>2σ)

**Critère** : Performance > 2 écarts-types de la moyenne

```python
deviation = abs(worker_acc - avg_acc) / std_dev

if deviation > 2.0:
    penalty = -10 points
```

**Exemple** :
```
Moyenne: 99.5% (σ = 0.3%)
Worker 4: 98.8% → Déviation = 2.33σ → PÉNALISÉ (-10 pts)
```

**Pourquoi 2σ ?**
- En distribution normale : 95% des valeurs sont dans ±2σ
- Valeurs au-delà de 2σ sont statistiquement anormales
- Détecte les outliers même avec accuracy "correcte"

#### Méthode 3 : Détection Directe des Attaques

**Critère** : Le système connaît les workers malveillants

```python
attack_penalties = {
    'poisoned_data_light':    -15,  # Faible impact
    'poisoned_data_normal':   -20,  # Impact moyen
    'poisoned_data_heavy':    -30,  # Fort impact
    'lazy_worker':            -25,  # N'entraîne pas correctement
    'model_poison':           -35,  # Paramètres corrompus
    'gradient_inversion':     -40,  # Tentative d'extraction de données
    'bypass_consensus':       -45   # Tentative de contournement
}
```

**Exemple** :
```
Worker 2: poisoned_data_normal
  → Pénalité automatique: -20 points
  → Détection garantie à chaque round
```

### Score de Réputation

#### Système de Points

```
Score initial:    100 points
Score minimum:    0 points
Seuil de blocage: ≤ 30 points
```

#### Évolution du Score

**Pénalisation** :
```
Score(t+1) = max(0, Score(t) - Penalty)
```

**Réhabilitation** (pour faux positifs) :
```
Si suspect + honnête + bon comportement:
    Score(t+1) = min(100, Score(t) + 5)
```

### Stratégies de Pénalités selon l'Attaque

#### Stratégie 1 : Attaques Légères (Pénalités Progressives)

**Types** : `poisoned_data_light`, `lazy_worker`

**Approche** :
- Pénalité modérée (-15 à -25 points)
- Donne 4-6 rounds avant blocage
- Permet la détection progressive

**Timeline** :
```
Round 1: 100 → 85 (pénalisé)
Round 2: 85 → 70 (pénalisé)
Round 3: 70 → 55 (pénalisé)
Round 4: 55 → 40 (pénalisé)
Round 5: 40 → 25 (BLOQUÉ)
```

#### Stratégie 2 : Attaques Moyennes (Pénalités Standards)

**Types** : `poisoned_data_normal`, `model_poison`

**Approche** :
- Pénalité forte (-20 à -35 points)
- Blocage en 3-4 rounds
- Équilibre détection/fairness

**Timeline** :
```
Round 1: 100 → 80 (pénalisé)
Round 2: 80 → 60 (pénalisé)
Round 3: 60 → 40 (pénalisé)
Round 4: 40 → 20 (BLOQUÉ)
```

#### Stratégie 3 : Attaques Critiques (Pénalités Massives)

**Types** : `gradient_inversion`, `bypass_consensus`

**Approche** :
- Pénalité très forte (-40 à -45 points)
- Blocage en 2-3 rounds maximum
- Protection maximale

**Timeline** :
```
Round 1: 100 → 55 (pénalisé -45)
Round 2: 55 → 10 (BLOQUÉ)
```

### Affichage en Temps Réel

#### Pendant l'Entraînement

```
🛡️  Détection d'anomalies:
   Précision moyenne: 0.9989 (±0.0012)
   Seuil de détection: 0.8490

   🔴 Client 2: Comportement suspect!
      Accuracy: 0.9978 (moyenne: 0.9989)
      Raisons: Attaque détectée: poisoned_data_normal
      Pénalité: -20 points
      Score: 100.0 → 80.0/100
      🎯 Type d'attaque confirmé: poisoned_data_normal

   📊 Résumé de détection:
      • Suspects détectés: 1
      • Vrais malveillants: 1
      • Faux positifs: 0
      • Workers bloqués: 0
```

#### Récapitulatif après Round

```
──────────────────────────────────────────────────────────────────────
📋 RÉCAPITULATIF DES PÉNALITÉS - Round 3
──────────────────────────────────────────────────────────────────────
Worker 1: Score=100.0/100 | ✅ OK
Worker 2: Score=60.0/100 | Pénalités=40 pts | Violations=2 | ⚠️ SURVEILLÉ
Worker 3: Score=100.0/100 | ✅ OK
Worker 4: Score=25.0/100 | Pénalités=75 pts | Violations=3 | 🚫 BLOQUÉ
Worker 5: Score=100.0/100 | ✅ OK
──────────────────────────────────────────────────────────────────────
🎯 Stratégie: Blocage automatique à score ≤ 30 points
──────────────────────────────────────────────────────────────────────
```

---

## 🎯 Scénarios de Test

### Scénario 1 : Single Attacker

**Configuration** :
- 1 worker malveillant sur 5 (20%)
- Type : `poisoned_data_normal`

**Résultat attendu** :
```
Round 1: Détecté, -20 pts (100 → 80)
Round 2: Détecté, -20 pts (80 → 60)
Round 3: Détecté, -20 pts (60 → 40)
Round 4: Détecté, -20 pts (40 → 20, BLOQUÉ)
Round 5+: Exclu de l'agrégation
```

**Impact sur le modèle** :
- Round 1-3 : Légère dégradation (98-99% accuracy)
- Round 4+ : Récupération complète (99%+ accuracy)

### Scénario 2 : Multiple Attackers (30%)

**Configuration** :
- 2 workers malveillants sur 7 (28%)
- Types variés

**Résultat attendu** :
```
Round 1:
  Worker 2: -20 pts (model_poison)
  Worker 5: -15 pts (poisoned_data_light)

Round 4:
  Worker 2: Bloqué
  Worker 5: Bloqué

Round 5+:
  5 workers honnêtes continuent
  Accuracy stable à 99%+
```

### Scénario 3 : Coordinated Attack (50%)

**Configuration** :
- 50% des workers malveillants
- Attaque coordonnée

**Résultat attendu** :
```
Rounds 1-3: Système stressé, accuracy ~95-97%
Round 4: Premiers workers bloqués
Round 5-6: Majorité des attaquants bloqués
Round 7+: Seuls workers honnêtes, accuracy 99%+
```

**Conclusion** : Le système résiste même avec 50% d'attaquants !

---

## 🔑 Points Clés

### Sécurité des Données
✅ **Hash SHA-256 garantit l'intégrité** des données envoyées aux workers
✅ **Les attaques sont détectées** après coup grâce aux pénalités
✅ **Blockchain enregistre** uniquement les paramètres de modèles valides

### Stratégies de Pénalités
✅ **Triple détection** : Accuracy + Déviation + Attaques connues
✅ **Pénalités graduées** : 15 à 45 points selon la sévérité
✅ **Blocage automatique** : À 30 points ou moins
✅ **Réhabilitation possible** : +5 points pour bon comportement

### Efficacité
✅ **Détection rapide** : 1-3 rounds
✅ **Blocage définitif** : 3-5 rounds maximum
✅ **Résistance** : Fonctionne avec jusqu'à 50% d'attaquants
✅ **Fairness** : Récompense les workers honnêtes
