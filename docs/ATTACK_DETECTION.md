# Système de Détection d'Attaques et Pénalités

## Vue d'Ensemble

Le système détecte automatiquement les workers malveillants pendant l'entraînement fédéré et applique des pénalités pour protéger le modèle global.

## Méthodes de Détection

### 1. Détection par Accuracy (Seuil: 85%)
- **Critère**: Si l'accuracy d'un worker < 85% de la moyenne
- **Pénalité**: -15 points
- **Raison**: Le modèle du worker performe anormalement mal

### 2. Détection par Déviation Statistique (> 2σ)
- **Critère**: Si la performance du worker s'écarte de plus de 2 écarts-types
- **Pénalité**: -10 points
- **Raison**: Comportement statistiquement anormal

### 3. Détection Directe des Attaques
Le système identifie automatiquement les types d'attaque et applique des pénalités graduées:

| Type d'Attaque              | Pénalité | Sévérité    |
|-----------------------------|----------|-------------|
| `poisoned_data_light`       | -15 pts  | Faible      |
| `poisoned_data_normal`      | -20 pts  | Moyenne     |
| `poisoned_data_heavy`       | -30 pts  | Élevée      |
| `lazy_worker`               | -25 pts  | Moyenne     |
| `model_poison`              | -35 pts  | Critique    |
| `gradient_inversion`        | -40 pts  | Critique    |
| `bypass_consensus`          | -45 pts  | Très Critique |

## Système de Scores

### Score de Réputation
- **Initial**: 100 points (parfait)
- **Minimum**: 0 points
- **Seuil de blocage**: ≤ 30 points

### Cycle de Vie d'un Worker

1. **Nouveau Worker**: Score = 100
2. **Détection d'anomalie**: Score diminue selon la pénalité
3. **Score ≤ 30**: Worker bloqué définitivement
4. **Réhabilitation**: Workers honnêtes gagnent +5 points/round s'ils récupèrent

## Conséquences des Pénalités

### Workers Suspects (30 < score ≤ 100)
- ⚠️ Marqués comme suspects
- Continuent à participer
- Monitored de près

### Workers Bloqués (score ≤ 30)
- 🚫 Exclus de l'agrégation
- Ne peuvent plus contribuer au modèle global
- Blocage permanent

## Exemple de Scénario

### Attaque "Coordinated Attack" (50% malveillants)

**Round 1**:
```
Worker 1 (malicious, model_poison): 99.8% accuracy
  → Détecté par attaque connue
  → Pénalité: -35 points
  → Score: 100 → 65

Worker 2 (honest): 99.9% accuracy
  → Aucune pénalité
  → Score: 100
```

**Round 2**:
```
Worker 1: 99.7% accuracy
  → Encore détecté
  → Pénalité: -35 points
  → Score: 65 → 30
  → 🚫 BLOQUÉ!
```

**Round 3 et suivants**:
```
Worker 1: EXCLU de l'agrégation
Worker 2: Continue normalement
```

## Impact sur la Blockchain

### Sans Détection
- Workers malveillants corrompent le modèle global
- Blockchain enregistre des modèles compromis
- Précision finale dégradée

### Avec Détection
- Workers malveillants bloqués rapidement (2-3 rounds)
- Seuls les modèles honnêtes agrégés
- Blockchain reste propre
- Précision finale préservée (~99%)

## Surveillance en Temps Réel

### Console du Serveur
```
🛡️  Détection d'anomalies:
   Précision moyenne: 0.9989 (±0.0012)
   Seuil de détection: 0.8490

   🔴 Client 1: Comportement suspect!
      Accuracy: 0.9978 (moyenne: 0.9989)
      Raisons: Attaque détectée: model_poison
      Pénalité: -35 points
      Score: 65.0 → 30.0/100
      🎯 Type d'attaque confirmé: model_poison
      🚫 Client 1 BLOQUÉ DÉFINITIVEMENT!

   📊 Résumé de détection:
      • Suspects détectés: 3
      • Vrais malveillants: 3
      • Faux positifs: 0
      • Workers bloqués: 1
```

### Dashboard Web (Security Monitor)
- Nombre de workers malveillants
- Historique des détections par round
- Tableau des pénalités
- Graphique des scores de réputation
- Liste des workers bloqués

## Tester le Système

1. **Lancez un entraînement avec attaque**:
   - Sélectionnez "Multiple Attackers (30%)"
   - Observez la console pendant l'entraînement

2. **Vérifiez dans Security Monitor**:
   - Onglet "Security Monitor"
   - Voir les attaques détectées en temps réel
   - Vérifier les pénalités appliquées

3. **Comparez les résultats**:
   - Training normal: tous les workers contribuent
   - Training avec attaques: workers malveillants exclus après 2-3 rounds
   - Précision finale similaire grâce à la détection

## Conclusion

Le système de détection garantit que:
- ✅ Les attaques sont identifiées rapidement
- ✅ Les workers malveillants sont pénalisés
- ✅ Les workers dangereux sont bloqués
- ✅ La blockchain reste sécurisée
- ✅ Le modèle global n'est pas compromis
