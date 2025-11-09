# 🎯 Guide : Attaques Diversifiées - Observer les Pénalités en Action

## 📋 Nouveau Scénario : "Diverse Attacks"

Ce scénario a été spécialement créé pour vous permettre d'observer comment **différents types d'attaques reçoivent différentes pénalités** et sont bloqués à des moments différents.

---

## 🎬 Comment Lancer le Test

### 1️⃣ Ouvrez le Dashboard
```
http://localhost:5000
```

### 2️⃣ Configurez les Paramètres
- **Number of Workers**: `7` (recommandé pour voir tous les types d'attaques)
- **Number of Rounds**: `6-8` (pour observer le blocage progressif)
- **Attack Scenario**: Sélectionnez **"⭐ Diverse Attacks (All penalty levels - RECOMMENDED)"**

### 3️⃣ Lancez l'Entraînement
Cliquez sur **"Start Training"** et observez la console + le dashboard.

---

## 🔍 Ce Que Vous Allez Observer

### 📊 Distribution des Attaques par Worker

| Worker | Type d'Attaque | Pénalité/Round | Bloqué au Round | Sévérité |
|--------|----------------|----------------|-----------------|----------|
| **Worker 1** | Poisoned Data Light (10%) | **-15 pts** | Round 7 | 🟡 Faible |
| **Worker 2** | Poisoned Data (30%) | **-20 pts** | Round 5 | 🟠 Moyen |
| **Worker 3** | Lazy Worker | **-25 pts** | Round 4 | 🟠 Moyen-Élevé |
| **Worker 4** | Poisoned Data Heavy (50%) | **-30 pts** | Round 3-4 | 🔴 Élevé |
| **Worker 5** | Model Poison | **-35 pts** | Round 3 | 🔴 Critique |
| **Worker 6** | Gradient Inversion | **-40 pts** | Round 2-3 | 🔴 Très Critique |
| **Worker 7** | Bypass Consensus | **-45 pts** | Round 2 | 🔴 Maximal |

### 🎯 Seuil de Blocage : **Score ≤ 30 points**

---

## 📈 Timeline Prévue (8 Rounds)

### **Round 1** - Tous Actifs
```
Worker 1: 100 → 85/100  ✅ OK
Worker 2: 100 → 80/100  ✅ OK
Worker 3: 100 → 75/100  ✅ OK
Worker 4: 100 → 70/100  ✅ OK
Worker 5: 100 → 65/100  ⚠️  SURVEILLÉ
Worker 6: 100 → 60/100  ⚠️  SURVEILLÉ
Worker 7: 100 → 55/100  ⚠️  SURVEILLÉ
```

### **Round 2** - Premiers Blocages
```
Worker 1: 85 → 70/100   ⚠️  SURVEILLÉ
Worker 2: 80 → 60/100   ⚠️  SURVEILLÉ
Worker 3: 75 → 50/100   ⚠️  SURVEILLÉ
Worker 4: 70 → 40/100   ⚠️  SURVEILLÉ
Worker 5: 65 → 30/100   ⚠️  LIMITE CRITIQUE
Worker 6: 60 → 20/100   🚫 BLOQUÉ
Worker 7: 55 → 10/100   🚫 BLOQUÉ

🚫 2 workers exclus de l'agrégation
```

### **Round 3** - Cascade de Blocages
```
Worker 1: 70 → 55/100   ⚠️  SURVEILLÉ
Worker 2: 60 → 40/100   ⚠️  SURVEILLÉ
Worker 3: 50 → 25/100   🚫 BLOQUÉ
Worker 4: 40 → 10/100   🚫 BLOQUÉ
Worker 5: 30 → -5/100   🚫 BLOQUÉ

🚫 5 workers exclus de l'agrégation
```

### **Round 4-5** - Stabilisation
```
Worker 1: 55 → 40 → 25/100   ⚠️  → 🚫 BLOQUÉ (Round 5)
Worker 2: 40 → 20/100         🚫 BLOQUÉ

🚫 Seuls les workers honnêtes restent actifs
```

---

## 🖥️ Console Output - Ce Que Vous Verrez

### Détection des Attaques
```bash
🛡️  Détection d'anomalies:
   Précision moyenne: 0.9976 (±0.0017)
   Seuil de détection: 0.8479
   
   🔴 Client 7: Comportement suspect!
      Accuracy: 0.9957 (moyenne: 0.9976)
      Raisons: Attaque détectée: bypass_consensus
      Pénalité: -45.0 points
      Score: 55.0 → 10.0/100
      🎯 Type d'attaque confirmé: bypass_consensus
      🚫 Client 7 BLOQUÉ DÉFINITIVEMENT!
   
   🔴 Client 6: Comportement suspect!
      Accuracy: 0.9962 (moyenne: 0.9976)
      Raisons: Attaque détectée: gradient_inversion
      Pénalité: -40.0 points
      Score: 60.0 → 20.0/100
      🎯 Type d'attaque confirmé: gradient_inversion
      🚫 Client 6 BLOQUÉ DÉFINITIVEMENT!
```

### Récapitulatif des Pénalités
```bash
──────────────────────────────────────────────────────────────────────
📋 RÉCAPITULATIF DES PÉNALITÉS - Round 2
──────────────────────────────────────────────────────────────────────
Worker 7: Score=10.0/100  | Pénalités=90 pts  | Violations=2 | 🚫 BLOQUÉ
Worker 6: Score=20.0/100  | Pénalités=80 pts  | Violations=2 | 🚫 BLOQUÉ
Worker 5: Score=30.0/100  | Pénalités=70 pts  | Violations=2 | ⚠️  SURVEILLÉ
Worker 4: Score=40.0/100  | Pénalités=60 pts  | Violations=2 | ⚠️  SURVEILLÉ
Worker 3: Score=50.0/100  | Pénalités=50 pts  | Violations=2 | ⚠️  SURVEILLÉ
Worker 2: Score=60.0/100  | Pénalités=40 pts  | Violations=2 | ⚠️  SURVEILLÉ
Worker 1: Score=70.0/100  | Pénalités=30 pts  | Violations=2 | ⚠️  SURVEILLÉ
──────────────────────────────────────────────────────────────────────
🎯 Stratégie: Blocage automatique à score ≤ 30 points
──────────────────────────────────────────────────────────────────────
```

---

## 📊 Dashboard - Security Monitor

### Stat Cards (Round 2)
```
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ Attack Scenario │ Malicious Count │  Blocked Count  │ Suspicious Count│
│ diverse_attacks │        7        │        2        │        5        │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

### Detection History Table
| Round | Worker ID | Attack Type | Accuracy | Status |
|-------|-----------|-------------|----------|--------|
| 2 | 7 | BYPASS CONSENSUS | 0.9957 | MALICIOUS |
| 2 | 6 | GRADIENT INVERSION | 0.9962 | MALICIOUS |
| 2 | 5 | MODEL POISON | 0.9968 | MALICIOUS |
| 2 | 4 | POISONED DATA HEAVY | 0.9972 | MALICIOUS |
| ... | ... | ... | ... | ... |

### Penalties Table
| Worker ID | Total Penalty | Violations | Affected Rounds | Status |
|-----------|---------------|------------|-----------------|--------|
| 7 | 90 | 2 | [1, 2] | BLOCKED |
| 6 | 80 | 2 | [1, 2] | BLOCKED |
| 5 | 70 | 2 | [1, 2] | PENALIZED |
| 4 | 60 | 2 | [1, 2] | PENALIZED |
| ... | ... | ... | ... | ... |

### Reputation Chart
```
100 ┤                                           
    │ █                                        
 80 ┤ █                                        
    │ █  █                                     
 60 ┤ █  █  █                                  
    │ █  █  █  █                               
 40 ┤ █  █  █  █  █                            
    │ █  █  █  █  █  █                         
 20 ┤ █  █  █  █  █  █  █                      
    │ █  █  █  █  █  █  █                      
  0 └─┴──┴──┴──┴──┴──┴──┴─────────────────────
     1  2  3  4  5  6  7  (Workers)
     
Légende:
🟢 Vert (≥80): Bonne réputation
🟠 Orange (50-79): Réputation surveillée
🔴 Rouge (<50): Réputation critique / Bloqué
```

---

## 🎯 Avantages de Ce Scénario

### ✅ Comparaison Directe
- Vous voyez **7 types d'attaques différentes** en même temps
- Chaque attaque a une **pénalité différente** (-15 à -45 pts)
- Les blocages arrivent à des **moments différents**

### ✅ Visualisation Claire
- **Console**: Affiche les pénalités en temps réel avec raisons détaillées
- **Dashboard**: Graphique montrant la dégradation progressive des scores
- **Tableau**: Liste tous les workers avec leur statut

### ✅ Preuve du Système
- Démontre que les **attaques légères** prennent plus de temps à bloquer
- Démontre que les **attaques critiques** sont bloquées immédiatement
- Prouve que le système est **gradué et équitable**

---

## 🆚 Comparaison avec D'autres Scénarios

### Scénario Précédent : "Multiple Attackers"
❌ **Problème**: Tous les workers malveillants avaient souvent la même attaque
❌ **Résultat**: Blocage simultané, difficile de voir la différence

### Nouveau Scénario : "Diverse Attacks"
✅ **Avantage**: Chaque worker a une attaque différente
✅ **Résultat**: Blocage progressif, permet d'observer toutes les pénalités

---

## 🚀 Scénarios de Test Recommandés

### 1️⃣ **Test Complet** (Recommandé)
```
Workers: 7
Rounds: 8
Attack: Diverse Attacks
```
**Objectif**: Observer toutes les pénalités et blocages progressifs

### 2️⃣ **Test Rapide**
```
Workers: 5
Rounds: 5
Attack: Diverse Attacks
```
**Objectif**: Voir rapidement les attaques critiques être bloquées

### 3️⃣ **Test Comparatif**
```
Premier Run:
- Attack: No Attack → Précision finale: ~0.99

Deuxième Run:
- Attack: Diverse Attacks → Précision finale: ~0.99 (même résultat!)
```
**Objectif**: Prouver que le système bloque les attaquants et maintient la performance

---

## 📖 Documentation Complémentaire

- **PENALTIES_GUIDE.md**: Guide complet sur les stratégies de pénalités
- **DATA_SECURITY.md**: Explications sur l'intégrité des données (SHA-256)
- **ATTACK_DETECTION.md**: Détails techniques du système de détection

---

## 💡 Conseils d'Observation

### Dans la Console
1. 🔍 **Recherchez**: `📋 RÉCAPITULATIF DES PÉNALITÉS`
2. 📊 **Comparez**: Les scores de chaque worker
3. 🚫 **Notez**: Quel worker est bloqué en premier (celui avec -45 pts)

### Dans le Dashboard
1. 🖱️ **Cliquez**: Onglet "Security Monitor"
2. 📈 **Observez**: Le graphique des réputations (barres de différentes hauteurs)
3. 📋 **Vérifiez**: La table des pénalités (colonnes "Total Penalty" et "Status")

### Questions à Se Poser
- ❓ Quel worker est bloqué en premier ? → **Worker 7** (bypass_consensus, -45 pts)
- ❓ Quel worker survit le plus longtemps ? → **Worker 1** (poisoned_data_light, -15 pts)
- ❓ Le système est-il équitable ? → **Oui**, les pénalités sont proportionnelles à la sévérité

---

## 🎉 Résultat Attendu

À la fin de l'entraînement, vous devriez voir :

### ✅ Système Fonctionnel
- Tous les workers malveillants détectés et bloqués
- Précision finale élevée (~99.9%)
- Rapport de sécurité complet

### ✅ Pénalités Graduées
- Attaques légères: Bloquées après 5-7 rounds
- Attaques critiques: Bloquées après 2-3 rounds
- Aucun faux positif

### ✅ Visualisation Complète
- Console: Récapitulatifs détaillés
- Dashboard: Graphiques et tableaux
- Documentation: Guides complets

---

**🎯 Prêt à Tester ?**

1. Ouvrez http://localhost:5000
2. Sélectionnez "Diverse Attacks"
3. Lancez et observez les pénalités en action ! 🚀
