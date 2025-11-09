# 🔄 Federated Learning Workflow - Architecture Complète

## Vue d'ensemble du Système

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        USER WEB INTERFACE                                │
│                     http://localhost:5000                                │
│                                                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │   Controls   │  │   Monitor    │  │  Consensus   │                  │
│  │ Start/Stop   │  │   Workers    │  │  Penalties   │                  │
│  │ Config       │  │   Progress   │  │  Scores      │                  │
│  └──────────────┘  └──────────────┘  └──────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         FLASK SERVER                                     │
│                    web_server_interactive.py                             │
│                                                                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                     │
│  │ API Routes  │  │ Threading   │  │ Real-time   │                     │
│  │ /start      │  │ Management  │  │ Updates     │                     │
│  │ /status     │  │ Callbacks   │  │ JSON Files  │                     │
│  └─────────────┘  └─────────────┘  └─────────────┘                     │
└─────────────────────────────────────────────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                   FEDERATED LEARNING ENGINE                              │
│                   federated_learning_ml.py                               │
│                                                                           │
│  ┌───────────────────────────────────────────────────────────────┐     │
│  │                    AGGREGATOR (Server)                         │     │
│  │  ┌──────────────────────────────────────────────────────┐    │     │
│  │  │ 1. Receive parameters from all workers               │    │     │
│  │  │ 2. Aggregate using Ensemble Voting                   │    │     │
│  │  │ 3. Calculate mean feature importances                │    │     │
│  │  │ 4. Evaluate global model on test set                 │    │     │
│  │  │ 5. Apply consensus mechanism                         │    │     │
│  │  │ 6. Penalize underperforming workers                  │    │     │
│  │  │ 7. Record in blockchain                              │    │     │
│  │  └──────────────────────────────────────────────────────┘    │     │
│  └───────────────────────────────────────────────────────────────┘     │
│                                                                           │
│        ┌─────────────┐  ┌─────────────┐  ┌─────────────┐               │
│        │  WORKER 1   │  │  WORKER 2   │  │  WORKER 3   │  ...          │
│        ├─────────────┤  ├─────────────┤  ├─────────────┤               │
│        │ 9600 samples│  │ 9600 samples│  │ 9600 samples│               │
│        │ RandomForest│  │ RandomForest│  │ RandomForest│               │
│        │ 50 trees    │  │ 50 trees    │  │ 50 trees    │               │
│        │ max_depth=10│  │ max_depth=10│  │ max_depth=10│               │
│        └─────────────┘  └─────────────┘  └─────────────┘               │
│               │                 │                 │                      │
│               └─────────────────┴─────────────────┘                      │
│                              ▼                                            │
│                   Send Parameters to Aggregator                          │
│                   - Feature importances                                  │
│                   - Model configuration                                  │
│                   - Training metrics                                     │
└─────────────────────────────────────────────────────────────────────────┘
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          BLOCKCHAIN                                      │
│                        src/blockchain.py                                 │
│                                                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
│  │ Block 0  │→ │ Block 1  │→ │ Block 2  │→ │ Block 3  │  ...          │
│  │ Genesis  │  │ Round 1  │  │ Round 2  │  │ Round 3  │               │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘               │
│       ▲                                                                   │
│       │ Proof of Work (difficulty = 2)                                   │
│       │ SHA-256 Hashing                                                  │
│       │ Chain Validation                                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

## 📊 Flux de Données Détaillé

### Round d'Entraînement (Étape par Étape)

```
ROUND N:
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 1: LOCAL TRAINING (Parallel)                                 │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Worker 1:                Worker 2:                Worker 3:       │
│  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐ │
│  │ Load local  │         │ Load local  │         │ Load local  │ │
│  │ data (9600) │         │ data (9600) │         │ data (9600) │ │
│  └──────┬──────┘         └──────┬──────┘         └──────┬──────┘ │
│         │                       │                       │         │
│         ▼                       ▼                       ▼         │
│  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐ │
│  │ Normalize   │         │ Normalize   │         │ Normalize   │ │
│  │ with scaler │         │ with scaler │         │ with scaler │ │
│  └──────┬──────┘         └──────┬──────┘         └──────┬──────┘ │
│         │                       │                       │         │
│         ▼                       ▼                       ▼         │
│  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐ │
│  │   Train     │         │   Train     │         │   Train     │ │
│  │ RandomForest│         │ RandomForest│         │ RandomForest│ │
│  │  (50 trees) │         │  (50 trees) │         │  (50 trees) │ │
│  └──────┬──────┘         └──────┬──────┘         └──────┬──────┘ │
│         │                       │                       │         │
│         ▼                       ▼                       ▼         │
│  ┌─────────────┐         ┌─────────────┐         ┌─────────────┐ │
│  │  Calculate  │         │  Calculate  │         │  Calculate  │ │
│  │   accuracy  │         │   accuracy  │         │   accuracy  │ │
│  │   99.96%    │         │   99.95%    │         │   99.97%    │ │
│  └──────┬──────┘         └──────┬──────┘         └──────┬──────┘ │
│         │                       │                       │         │
└─────────┼───────────────────────┼───────────────────────┼─────────┘
          │                       │                       │
          └───────────────────────┴───────────────────────┘
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 2: SEND PARAMETERS TO AGGREGATOR                             │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Worker 1 sends:           Worker 2 sends:           Worker 3:     │
│  ┌────────────────┐        ┌────────────────┐       ┌────────┐    │
│  │ feature_imp:   │        │ feature_imp:   │       │  ...   │    │
│  │ [0.15, 0.12,   │        │ [0.14, 0.13,   │       │        │    │
│  │  0.11, 0.10...]│        │  0.11, 0.09...]│       │        │    │
│  │ n_estimators:50│        │ n_estimators:50│       │        │    │
│  │ max_depth: 10  │        │ max_depth: 10  │       │        │    │
│  │ n_features: 8  │        │ n_features: 8  │       │        │    │
│  └────────────────┘        └────────────────┘       └────────┘    │
│         │                         │                      │         │
│         └─────────────────────────┴──────────────────────┘         │
│                                   ▼                                 │
│                          ┌────────────────┐                         │
│                          │   AGGREGATOR   │                         │
│                          │   Collects All │                         │
│                          └────────────────┘                         │
└────────────────────────────────────────────────────────────────────┘
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 3: AGGREGATION                                                │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. Evaluate each worker on test set:                              │
│     Worker 1: 99.96% │ Worker 2: 99.95% │ Worker 3: 99.97%        │
│                                                                     │
│  2. Calculate mean feature importances:                            │
│     Feature 1: (0.15 + 0.14 + 0.14) / 3 = 0.143                   │
│     Feature 2: (0.12 + 0.13 + 0.13) / 3 = 0.127                   │
│     ...                                                             │
│                                                                     │
│  3. Ensemble Voting on test set:                                   │
│     For each test sample:                                          │
│       prediction_1 = worker_1.predict(sample)                      │
│       prediction_2 = worker_2.predict(sample)                      │
│       prediction_3 = worker_3.predict(sample)                      │
│       final_prediction = mode([pred_1, pred_2, pred_3])           │
│                                                                     │
│  4. Global accuracy: 99.98%                                        │
│                                                                     │
└────────────────────────────────────────────────────────────────────┘
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 4: CONSENSUS & PENALTIES                                     │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. Calculate average accuracy:                                    │
│     avg = (99.96 + 99.95 + 99.97 + 99.98 + 99.92) / 5 = 99.956%  │
│                                                                     │
│  2. Set consensus threshold (90% of average):                      │
│     threshold = 0.90 × 99.956% = 89.96%                          │
│                                                                     │
│  3. Check each worker:                                             │
│     ✅ Worker 1: 99.96% > 89.96% → OK (score: 1.0)               │
│     ✅ Worker 2: 99.95% > 89.96% → OK (score: 1.0)               │
│     ✅ Worker 3: 99.97% > 89.96% → OK (score: 1.0)               │
│     ✅ Worker 4: 99.98% > 89.96% → OK (score: 1.0)               │
│     ⚠️  Worker 5: 89.00% < 89.96% → PENALIZED (score: 0.5)       │
│                                                                     │
│  4. Apply penalties:                                               │
│     - Lower voting weight for penalized workers (future rounds)    │
│     - Display penalty badge in dashboard                           │
│     - Record penalty reason                                        │
│                                                                     │
└────────────────────────────────────────────────────────────────────┘
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 5: BLOCKCHAIN RECORDING                                      │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Block Data:                                                        │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ Index: N                                             │          │
│  │ Timestamp: 2025-11-08 19:45:32                      │          │
│  │ Previous Hash: 00a3f2...                            │          │
│  │ Data:                                                │          │
│  │   - round: N                                         │          │
│  │   - num_clients: 5                                   │          │
│  │   - model_hash: sha256(...)                         │          │
│  │   - aggregation_method: "Ensemble Voting"           │          │
│  │   - global_accuracy: 0.9998                         │          │
│  │   - avg_client_accuracy: 0.9996                     │          │
│  └─────────────────────────────────────────────────────┘          │
│                          ▼                                          │
│                  Proof of Work:                                     │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ nonce = 0                                            │          │
│  │ while True:                                          │          │
│  │   hash = SHA256(block_data + nonce)                 │          │
│  │   if hash.startswith("00"):  # difficulty = 2       │          │
│  │     break                                            │          │
│  │   nonce += 1                                         │          │
│  │                                                      │          │
│  │ Final hash: 00d4c9a7... (nonce: 243)               │          │
│  └─────────────────────────────────────────────────────┘          │
│                          ▼                                          │
│              Block added to chain ✅                               │
│                                                                     │
└────────────────────────────────────────────────────────────────────┘
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│ PHASE 6: REAL-TIME UPDATE                                          │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. Save realtime_progress.json:                                   │
│     {                                                               │
│       "round": N,                                                  │
│       "global_accuracy": 0.9998,                                   │
│       "workers": [...],                                            │
│       "parameters_sent": [...],                                    │
│       "aggregated_params": {...},                                  │
│       "consensus_data": {...}                                      │
│     }                                                               │
│                                                                     │
│  2. Trigger callback to Flask server                               │
│                                                                     │
│  3. Dashboard updates automatically via polling                    │
│                                                                     │
└────────────────────────────────────────────────────────────────────┘
```

## 🎯 Diagramme de Séquence

```
User          Dashboard       Flask Server      FL Engine       Workers      Blockchain
 │                │                 │                │             │              │
 │ Click Start    │                 │                │             │              │
 │───────────────>│                 │                │             │              │
 │                │  POST /start    │                │             │              │
 │                │────────────────>│                │             │              │
 │                │                 │ start_thread() │             │              │
 │                │                 │───────────────>│             │              │
 │                │                 │                │ create 5    │              │
 │                │                 │                │ workers     │              │
 │                │                 │                │────────────>│              │
 │                │                 │                │             │              │
 │                │  GET /status    │                │             │              │
 │                │────────────────>│                │             │              │
 │                │  {round: 0}     │                │             │              │
 │                │<────────────────│                │             │              │
 │ Update UI      │                 │                │             │              │
 │<───────────────│                 │                │             │              │
 │                │                 │                │             │              │
 │                │                 │     ROUND 1    │             │              │
 │                │                 │                │ train()     │              │
 │                │                 │                │────────────>│              │
 │                │                 │                │ local models│              │
 │                │                 │                │<────────────│              │
 │                │                 │                │             │              │
 │                │                 │                │ aggregate() │              │
 │                │                 │                │─────────────┘              │
 │                │                 │                │             │              │
 │                │                 │                │ consensus() │              │
 │                │                 │                │─────────────┘              │
 │                │                 │                │             │              │
 │                │                 │                │ add_block() │              │
 │                │                 │                │────────────────────────────>│
 │                │                 │                │ mine()      │              │
 │                │                 │                │<────────────────────────────│
 │                │                 │                │             │              │
 │                │                 │  callback()    │             │              │
 │                │                 │<───────────────│             │              │
 │                │                 │ save_json()    │             │              │
 │                │                 │────────────────┘             │              │
 │                │                 │                │             │              │
 │                │  GET /realtime  │                │             │              │
 │                │────────────────>│                │             │              │
 │                │  {workers:...}  │                │             │              │
 │                │<────────────────│                │             │              │
 │ Display workers│                 │                │             │              │
 │ & penalties    │                 │                │             │              │
 │<───────────────│                 │                │             │              │
 │                │                 │                │             │              │
 │     ... (repeat for rounds 2-5) ...                             │              │
 │                │                 │                │             │              │
 │                │  GET /results   │                │             │              │
 │                │────────────────>│                │             │              │
 │                │  Final results  │                │             │              │
 │                │<────────────────│                │             │              │
 │ Show results   │                 │                │             │              │
 │<───────────────│                 │                │             │              │
```

## 🔐 Sécurité et Validation

### Blockchain Integrity
```
Validation Process:
┌────────────────────────────────────┐
│ For each block in chain:           │
│   1. Verify hash matches data      │
│   2. Verify previous_hash matches  │
│   3. Verify PoW (hash starts "00") │
│   4. Verify timestamp order        │
│                                     │
│ Chain Valid ✅ → Display green     │
│ Chain Invalid ❌ → Display red     │
└────────────────────────────────────┘
```

### Consensus Mechanism
```
Quality Control:
┌────────────────────────────────────┐
│ Purpose: Identify bad actors       │
│                                     │
│ Threshold = 0.90 × avg_accuracy   │
│                                     │
│ If worker_accuracy < threshold:    │
│   - Mark as penalized              │
│   - Reduce voting weight           │
│   - Display warning badge          │
│   - Log reason                     │
│                                     │
│ Future: Could exclude from rounds  │
└────────────────────────────────────┘
```

---

**🎓 Ce workflow permet de comprendre chaque étape du processus d'apprentissage fédéré sécurisé par blockchain !**
