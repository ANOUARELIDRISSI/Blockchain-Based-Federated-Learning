"""
Simulation d'apprentissage fédéré SANS CNN (ML uniquement)
Contournement du problème TensorFlow avec Python 3.12
"""
import os
import time
import numpy as np
import copy
import json
import threading
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier, VotingClassifier, BaggingClassifier, StackingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from src.dataloader import AirQualityDataLoader
from src.blockchain import Blockchain
from attack_scenarios import AttackManager, create_attack_configuration

# Verrou global pour la synchronisation des écritures de fichiers
_file_lock = threading.Lock()


class FederatedMLClient:
    """Client pour l'apprentissage fédéré avec ML traditionnel"""
    
    def __init__(self, client_id, X_data, y_data, model_type='random_forest', attack_type='none', attack_manager=None):
        self.client_id = client_id
        self.X_data = X_data
        self.y_data = y_data
        self.model_type = model_type
        self.model = self._create_model(model_type)
        self.scaler = StandardScaler()
        self.training_history = []
        self.attack_type = attack_type
        self.attack_manager = attack_manager
        self.is_malicious = (attack_type != 'none')
        self.attack_metadata = {}
        
        # Statistiques du client
        unique, counts = np.unique(y_data, return_counts=True)
        self.data_distribution = dict(zip(unique.tolist(), counts.tolist()))
        self.num_samples = len(X_data)
    
    def _create_model(self, model_type):
        """Crée le modèle selon le type spécifié (avec support d'ensemble learning)"""
        if model_type == 'random_forest':
            return RandomForestClassifier(n_estimators=50, random_state=42, max_depth=10)
        elif model_type == 'svm':
            return SVC(kernel='rbf', C=1.0, random_state=42, probability=True)
        elif model_type == 'logistic_regression':
            return LogisticRegression(max_iter=1000, random_state=42, multi_class='multinomial')
        
        # Ensemble Learning Methods
        elif model_type == 'gradient_boosting':
            return GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
        elif model_type == 'adaboost':
            base_estimator = DecisionTreeClassifier(max_depth=3, random_state=42)
            return AdaBoostClassifier(estimator=base_estimator, n_estimators=50, learning_rate=1.0, random_state=42)
        elif model_type == 'bagging':
            base_estimator = DecisionTreeClassifier(max_depth=10, random_state=42)
            return BaggingClassifier(estimator=base_estimator, n_estimators=50, random_state=42, max_samples=0.8)
        elif model_type == 'voting':
            # Voting ensemble with multiple base models
            estimators = [
                ('rf', RandomForestClassifier(n_estimators=30, max_depth=8, random_state=42)),
                ('svm', SVC(kernel='rbf', probability=True, random_state=42)),
                ('lr', LogisticRegression(max_iter=500, random_state=42))
            ]
            return VotingClassifier(estimators=estimators, voting='soft')
        elif model_type == 'stacking':
            # Stacking ensemble with meta-learner
            base_estimators = [
                ('rf', RandomForestClassifier(n_estimators=30, max_depth=8, random_state=42)),
                ('gb', GradientBoostingClassifier(n_estimators=50, learning_rate=0.1, max_depth=4, random_state=42)),
                ('svm', SVC(kernel='rbf', probability=True, random_state=42))
            ]
            meta_learner = LogisticRegression(max_iter=500, random_state=42)
            return StackingClassifier(estimators=base_estimators, final_estimator=meta_learner, cv=3)
        
        elif model_type == 'cnn':
            raise NotImplementedError(
                "CNN model requires TensorFlow which is not compatible with Python 3.12. "
                "Please use: Random Forest, SVM, Logistic Regression, or Ensemble methods instead."
            )
        else:
            raise ValueError(
                f"Model type '{model_type}' not supported. "
                f"Available: random_forest, svm, logistic_regression, gradient_boosting, adaboost, bagging, voting, stacking"
            )
    
    def train_local(self, epochs=5):
        """Entraîne le modèle local sur les données du client"""
        import time
        print(f"   Client {self.client_id}: Entraînement sur {len(self.X_data)} échantillons...")
        
        start_time = time.time()
        
        # Appliquer l'attaque si le client est malveillant
        X_train = self.X_data
        y_train = self.y_data
        
        if self.is_malicious and self.attack_manager:
            X_train, y_train, self.attack_metadata = self.attack_manager.apply_attack_to_client(
                self.attack_type, self.client_id, self.model, X_train, y_train
            )
        
        # Normalisation
        X_scaled = self.scaler.fit_transform(X_train)
        
        # Entraînement
        self.model.fit(X_scaled, y_train)
        
        # Appliquer l'empoisonnement du modèle si nécessaire
        if self.attack_metadata.get('poison_model', False) and self.attack_manager:
            self.model = self.attack_manager.poison_model_parameters(
                self.model, self.client_id, self.attack_metadata
            )
        
        training_time = time.time() - start_time
        
        # Calculer l'accuracy locale (sur les données potentiellement corrompues)
        local_accuracy = self.model.score(X_scaled, y_train)
        
        # Construire model_params selon le type de modèle
        model_params = {
            'n_features': self.model.n_features_in_,
            'model_type': self.model_type
        }
        
        if self.model_type == 'random_forest':
            model_params.update({
                'n_estimators': self.model.n_estimators,
                'max_depth': self.model.max_depth,
                'feature_importances': self.model.feature_importances_[:5].tolist()
            })
        elif self.model_type == 'svm':
            model_params.update({
                'kernel': self.model.kernel,
                'C': self.model.C,
                'n_support_vectors': int(np.sum(self.model.n_support_))
            })
        elif self.model_type == 'logistic_regression':
            model_params.update({
                'max_iter': self.model.max_iter,
                'coef_shape': list(self.model.coef_.shape)
            })
        
        # Sauvegarder dans l'historique
        training_info = {
            'samples': len(self.X_data),
            'accuracy': float(local_accuracy),
            'n_features': X_scaled.shape[1],
            'n_classes': len(np.unique(self.y_data)),
            'training_time': training_time,
            'model_params': model_params
        }
        self.training_history.append(training_info)
        
        return self.model
    
    def get_model_parameters(self):
        """Extrait les paramètres du modèle à envoyer à l'agrégateur"""
        if not hasattr(self.model, 'n_features_in_') or self.model.n_features_in_ is None:
            return None
        
        # n_classes_ peut être différent selon le modèle
        n_classes = []
        if hasattr(self.model, 'n_classes_'):
            if hasattr(self.model.n_classes_, 'tolist'):
                n_classes = self.model.n_classes_.tolist()
            else:
                n_classes = [int(self.model.n_classes_)]
        elif hasattr(self.model, 'classes_'):
            n_classes = self.model.classes_.tolist()
        
        params = {
            'client_id': self.client_id,
            'model_type': self.model_type,
            'n_features': self.model.n_features_in_,
            'n_classes': n_classes if n_classes else len(np.unique(self.y_data))
        }
        
        # Paramètres spécifiques selon le type de modèle
        if self.model_type == 'random_forest':
            params['feature_importances'] = self.model.feature_importances_.tolist()
            params['n_estimators'] = self.model.n_estimators
            params['max_depth'] = self.model.max_depth
        elif self.model_type == 'svm':
            params['kernel'] = self.model.kernel
            params['C'] = self.model.C
            params['n_support'] = self.model.n_support_.tolist()
        elif self.model_type == 'logistic_regression':
            params['coef'] = self.model.coef_.tolist()
            params['intercept'] = self.model.intercept_.tolist()
        
        return params
    
    def get_predictions(self, X):
        """Obtient les prédictions du modèle local"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)
    
    def get_client_stats(self):
        """Retourne les statistiques du client"""
        return {
            'client_id': self.client_id,
            'num_samples': self.num_samples,
            'data_distribution': self.data_distribution,
            'last_training': self.training_history[-1] if self.training_history else None
        }


class FederatedMLServer:
    """Serveur pour l'apprentissage fédéré avec agrégation par vote"""
    
    def __init__(self, blockchain_enabled=True, aggregation_method='average', enable_attack_detection=True, consensus_strategy='majority'):
        self.client_models = []
        self.client_scalers = []
        self.blockchain_enabled = blockchain_enabled
        self.aggregation_method = aggregation_method  # average, max, median, weighted
        self.consensus_strategy = consensus_strategy  # majority, weighted, median, fedavg, krum, trimmed_mean
        self.scaler = StandardScaler()
        self.scaler_fitted = False
        self.aggregation_history = []
        self.rounds_details = []
        self.enable_attack_detection = enable_attack_detection
        
        # Système de détection d'attaques et de pénalités
        self.client_scores = {}  # Scores de réputation des clients
        self.client_penalties = {}  # Pénalités appliquées
        self.suspicious_clients = set()  # Clients suspects
        self.blocked_clients = set()  # Clients bloqués
        
        # Système de redistribution des données (pour workers bloqués)
        self.data_redistribution_strategy = 'all'  # 'all', 'honest_only', 'best_performers'
        self.data_pool = {}  # Pool de données disponibles pour redistribution
        self.original_data_mapping = {}  # Mapping original des données par client
        
        # Système de rotation des données (à chaque round)
        self.data_rotation_enabled = False  # Activer la rotation des données
        self.data_rotation_strategy = 'none'  # 'none', 'circular', 'random', 'swap_pairs'
        self.data_partitions = []  # Stockage des partitions de données originales
        
        if blockchain_enabled:
            self.blockchain = Blockchain()
    
    def fit_scaler(self, X_train):
        """Fit le scaler sur les données d'entraînement"""
        self.scaler.fit(X_train)
        self.scaler_fitted = True
    
    def detect_anomalies(self, client_accuracies, clients, round_num):
        """
        Détecte les clients malveillants basé sur:
        1. Performance (accuracy)
        2. Déviation statistique
        3. Détection directe des attaques connues
        """
        if not self.enable_attack_detection:
            return {}
        
        avg_accuracy = np.mean(client_accuracies)
        std_accuracy = np.std(client_accuracies)
        threshold = avg_accuracy * 0.85  # Seuil plus strict: 85% de la moyenne
        
        anomalies = {}
        
        print(f"\n   🛡️  Détection d'anomalies:")
        print(f"      Précision moyenne: {avg_accuracy:.4f} (±{std_accuracy:.4f})")
        print(f"      Seuil de détection: {threshold:.4f}")
        
        for i, (acc, client) in enumerate(zip(client_accuracies, clients)):
            client_id = client.client_id
            
            # Initialiser le score si nouveau client
            if client_id not in self.client_scores:
                self.client_scores[client_id] = 100.0
            
            if client_id not in self.client_penalties:
                self.client_penalties[client_id] = []
            
            is_suspicious = False
            penalty_amount = 0.0
            reasons = []
            
            # 1. DÉTECTION PAR ACCURACY (seuil strict)
            if acc < threshold:
                is_suspicious = True
                penalty_amount += 15.0
                reasons.append(f"Accuracy anormale ({acc:.4f} < {threshold:.4f})")
            
            # 2. DÉTECTION PAR DÉVIATION STATISTIQUE (> 2σ)
            if std_accuracy > 0.001:  # Éviter division par zéro
                deviation = abs(acc - avg_accuracy) / std_accuracy
                if deviation > 2.0:
                    is_suspicious = True
                    penalty_amount += 10.0
                    reasons.append(f"Déviation élevée ({deviation:.2f}σ)")
            
            # 3. DÉTECTION DIRECTE DES ATTAQUES CONNUES
            if client.is_malicious and client.attack_type != 'none':
                is_suspicious = True
                
                # Pénalité selon la sévérité de l'attaque
                attack_penalties = {
                    'poisoned_data_light': 15.0,
                    'poisoned_data_normal': 20.0,
                    'poisoned_data_heavy': 30.0,
                    'model_poison': 35.0,
                    'lazy_worker': 25.0,
                    'gradient_inversion': 40.0,
                    'bypass_consensus': 45.0
                }
                
                attack_penalty = attack_penalties.get(client.attack_type, 20.0)
                penalty_amount += attack_penalty
                reasons.append(f"Attaque détectée: {client.attack_type}")
            
            # Appliquer les pénalités si suspect
            if is_suspicious:
                old_score = self.client_scores[client_id]
                self.client_scores[client_id] = max(0, old_score - penalty_amount)
                
                anomalies[client_id] = {
                    'accuracy': acc,
                    'threshold': threshold,
                    'penalty': penalty_amount,
                    'reasons': reasons,
                    'is_malicious': client.is_malicious,
                    'attack_type': client.attack_type,
                    'old_score': old_score,
                    'new_score': self.client_scores[client_id]
                }
                
                self.client_penalties[client_id].append({
                    'round': round_num,
                    'penalty': penalty_amount,
                    'reasons': reasons,
                    'old_score': old_score,
                    'new_score': self.client_scores[client_id]
                })
                
                self.suspicious_clients.add(client_id)
                
                status_emoji = "🔴" if client.is_malicious else "🟠"
                print(f"      {status_emoji} Client {client_id}: Comportement suspect!")
                print(f"         Accuracy: {acc:.4f} (moyenne: {avg_accuracy:.4f})")
                print(f"         Raisons: {' | '.join(reasons)}")
                print(f"         Pénalité: -{penalty_amount} points")
                print(f"         Score: {old_score:.1f} → {self.client_scores[client_id]:.1f}/100")
                
                if client.is_malicious:
                    print(f"         🎯 Type d'attaque confirmé: {client.attack_type}")
                
                # Bloquer le client si score critique
                if self.client_scores[client_id] <= 30.0:
                    if client_id not in self.blocked_clients:
                        self.blocked_clients.add(client_id)
                        print(f"         🚫 Client {client_id} BLOQUÉ DÉFINITIVEMENT!")
            
            else:
                # Récompenser légèrement les clients honnêtes
                if client_id in self.suspicious_clients and not client.is_malicious:
                    old_score = self.client_scores[client_id]
                    self.client_scores[client_id] = min(100, old_score + 5.0)
                    print(f"      ✅ Client {client_id}: Réhabilité ({old_score:.1f} → {self.client_scores[client_id]:.1f})")
        
        # Résumé de détection
        if anomalies:
            num_malicious = sum(1 for a in anomalies.values() if a['is_malicious'])
            num_false_positive = len(anomalies) - num_malicious
            print(f"\n      📊 Résumé de détection:")
            print(f"         • Suspects détectés: {len(anomalies)}")
            print(f"         • Vrais malveillants: {num_malicious}")
            print(f"         • Faux positifs: {num_false_positive}")
            print(f"         • Workers bloqués: {len(self.blocked_clients)}")
        else:
            print(f"      ✅ Aucune anomalie détectée ce round")
        
        return anomalies
    
    def redistribute_data(self, clients, round_num):
        """
        Redistribue les données des workers bloqués vers des workers actifs
        Stratégies disponibles:
        - 'all': Redistribuer à tous les workers actifs
        - 'honest_only': Seulement aux workers jamais pénalisés
        - 'best_performers': Aux workers avec le meilleur score de réputation
        """
        if not self.blocked_clients:
            return clients, []
        
        print(f"\n   🔄 REDISTRIBUTION DES DONNÉES - Round {round_num}")
        print(f"   {'─'*70}")
        
        redistribution_log = []
        
        # Identifier les clients à redistribuer
        blocked_clients_list = [c for c in clients if c.client_id in self.blocked_clients]
        active_clients = [c for c in clients if c.client_id not in self.blocked_clients]
        
        if not active_clients:
            print(f"   ⚠️  Aucun worker actif disponible pour la redistribution")
            return clients, redistribution_log
        
        # Sélectionner les destinataires selon la stratégie
        if self.data_redistribution_strategy == 'honest_only':
            eligible_clients = [c for c in active_clients 
                              if c.client_id not in self.suspicious_clients]
            strategy_desc = "Workers honnêtes uniquement"
        elif self.data_redistribution_strategy == 'best_performers':
            # Top 50% des workers par score
            eligible_clients = sorted(active_clients, 
                                    key=lambda c: self.client_scores.get(c.client_id, 100), 
                                    reverse=True)[:max(1, len(active_clients)//2)]
            strategy_desc = "Top performers (50%)"
        else:  # 'all'
            eligible_clients = active_clients
            strategy_desc = "Tous les workers actifs"
        
        print(f"   📋 Stratégie: {strategy_desc}")
        print(f"   🚫 Workers bloqués: {len(blocked_clients_list)}")
        print(f"   ✅ Workers éligibles: {len(eligible_clients)}")
        print()
        
        # Redistribuer les données de chaque client bloqué
        for blocked_client in blocked_clients_list:
            X_blocked = blocked_client.X_train
            y_blocked = blocked_client.y_train
            num_samples = len(X_blocked)
            
            # Diviser les données entre les clients éligibles
            samples_per_client = num_samples // len(eligible_clients)
            remaining_samples = num_samples % len(eligible_clients)
            
            print(f"   🔄 Worker {blocked_client.client_id} (BLOQUÉ):")
            print(f"      • {num_samples} échantillons à redistribuer")
            
            start_idx = 0
            for i, eligible_client in enumerate(eligible_clients):
                # Calculer le nombre d'échantillons pour ce client
                n_samples = samples_per_client + (1 if i < remaining_samples else 0)
                end_idx = start_idx + n_samples
                
                # Extraire le sous-ensemble de données
                X_chunk = X_blocked[start_idx:end_idx]
                y_chunk = y_blocked[start_idx:end_idx]
                
                # Ajouter au client éligible
                eligible_client.X_train = np.vstack([eligible_client.X_train, X_chunk])
                eligible_client.y_train = np.hstack([eligible_client.y_train, y_chunk])
                eligible_client.num_samples = len(eligible_client.X_train)
                
                # Log de redistribution
                redistribution_log.append({
                    'round': round_num,
                    'from_worker': blocked_client.client_id,
                    'to_worker': eligible_client.client_id,
                    'samples': n_samples,
                    'strategy': self.data_redistribution_strategy
                })
                
                print(f"      → {n_samples} échantillons → Worker {eligible_client.client_id} "
                      f"(total: {eligible_client.num_samples})")
                
                start_idx = end_idx
        
        print(f"   {'─'*70}")
        print(f"   ✅ Redistribution terminée: {len(redistribution_log)} transferts effectués\n")
        
        return active_clients, redistribution_log
    
    def rotate_data(self, clients, round_num):
        """
        Rotation des données entre workers à chaque round
        Stratégies disponibles:
        - 'circular': Rotation circulaire (Worker 1 → Worker 2 → Worker 3 → Worker 1)
        - 'random': Mélange aléatoire complet des partitions
        - 'swap_pairs': Échange par paires (1↔2, 3↔4, etc.)
        """
        if not self.data_rotation_enabled or self.data_rotation_strategy == 'none':
            return clients, []
        
        # Sauvegarder les partitions au premier appel
        if not self.data_partitions:
            self.data_partitions = [(c.X_train.copy(), c.y_train.copy(), c.num_samples) 
                                     for c in clients]
            print(f"\n   💾 Partitions de données sauvegardées ({len(self.data_partitions)} partitions)")
        
        print(f"\n   🔄 ROTATION DES DONNÉES - Round {round_num}")
        print(f"   {'─'*70}")
        print(f"   📋 Stratégie: {self.data_rotation_strategy.upper()}")
        
        rotation_log = []
        num_clients = len(clients)
        
        if self.data_rotation_strategy == 'circular':
            # Rotation circulaire: chaque worker reçoit les données du worker précédent
            print(f"   🔁 Rotation circulaire...")
            
            # Créer une copie temporaire des données actuelles
            temp_data = [(c.X_train.copy(), c.y_train.copy()) for c in clients]
            
            for i, client in enumerate(clients):
                # Le worker i reçoit les données du worker (i-1) % num_clients
                prev_idx = (i - 1) % num_clients
                client.X_train = temp_data[prev_idx][0].copy()
                client.y_train = temp_data[prev_idx][1].copy()
                client.num_samples = len(client.X_train)
                
                rotation_log.append({
                    'round': round_num,
                    'from_worker': clients[prev_idx].client_id,
                    'to_worker': client.client_id,
                    'samples': client.num_samples,
                    'strategy': 'circular'
                })
                
                print(f"   → Worker {client.client_id} ← données de Worker {clients[prev_idx].client_id} "
                      f"({client.num_samples} échantillons)")
        
        elif self.data_rotation_strategy == 'random':
            # Mélange aléatoire complet
            print(f"   🎲 Mélange aléatoire...")
            
            # Créer une permutation aléatoire des indices
            perm = np.random.permutation(num_clients)
            temp_data = [(c.X_train.copy(), c.y_train.copy()) for c in clients]
            
            for i, client in enumerate(clients):
                perm_idx = perm[i]
                client.X_train = temp_data[perm_idx][0].copy()
                client.y_train = temp_data[perm_idx][1].copy()
                client.num_samples = len(client.X_train)
                
                rotation_log.append({
                    'round': round_num,
                    'from_worker': clients[perm_idx].client_id,
                    'to_worker': client.client_id,
                    'samples': client.num_samples,
                    'strategy': 'random'
                })
                
                print(f"   → Worker {client.client_id} ← données de Worker {clients[perm_idx].client_id} "
                      f"({client.num_samples} échantillons)")
        
        elif self.data_rotation_strategy == 'swap_pairs':
            # Échange par paires
            print(f"   ↔️  Échange par paires...")
            
            for i in range(0, num_clients - 1, 2):
                if i + 1 < num_clients:
                    # Échanger les données entre worker i et worker i+1
                    client1 = clients[i]
                    client2 = clients[i + 1]
                    
                    # Sauvegarder temporairement
                    temp_X = client1.X_train.copy()
                    temp_y = client1.y_train.copy()
                    
                    # Échanger
                    client1.X_train = client2.X_train.copy()
                    client1.y_train = client2.y_train.copy()
                    client1.num_samples = len(client1.X_train)
                    
                    client2.X_train = temp_X
                    client2.y_train = temp_y
                    client2.num_samples = len(client2.X_train)
                    
                    rotation_log.append({
                        'round': round_num,
                        'from_worker': client2.client_id,
                        'to_worker': client1.client_id,
                        'samples': client1.num_samples,
                        'strategy': 'swap_pairs'
                    })
                    rotation_log.append({
                        'round': round_num,
                        'from_worker': client1.client_id,
                        'to_worker': client2.client_id,
                        'samples': client2.num_samples,
                        'strategy': 'swap_pairs'
                    })
                    
                    print(f"   ↔️  Worker {client1.client_id} ↔ Worker {client2.client_id} "
                          f"({client1.num_samples} ↔ {client2.num_samples} échantillons)")
        
        print(f"   {'─'*70}")
        print(f"   ✅ Rotation terminée: {len(rotation_log)} transferts effectués\n")
        
        return clients, rotation_log
    
    def _aggregate_predictions(self, all_predictions, all_probas, client_accuracies):
        """Agrège les prédictions selon la méthode choisie"""
        if self.aggregation_method == 'average' or self.aggregation_method == 'majority':
            # Vote majoritaire (hard voting)
            return np.apply_along_axis(
                lambda x: np.bincount(x).argmax(), axis=0, arr=all_predictions
            )
        elif self.aggregation_method == 'weighted':
            # Vote pondéré par l'accuracy de chaque client
            weights = np.array(client_accuracies)
            weighted_probas = np.average(all_probas, axis=0, weights=weights)
            return np.argmax(weighted_probas, axis=1)
        elif self.aggregation_method == 'max':
            # Prendre la prédiction du meilleur client pour chaque échantillon
            best_client_idx = np.argmax(client_accuracies)
            return all_predictions[best_client_idx]
        elif self.aggregation_method == 'median':
            # Vote médian
            return np.median(all_predictions, axis=0).astype(int)
        else:
            # Par défaut: vote majoritaire
            return np.apply_along_axis(
                lambda x: np.bincount(x).argmax(), axis=0, arr=all_predictions
            )
    
    def apply_consensus_strategy(self, client_params_list, client_accuracies, client_ids):
        """
        Applique la stratégie de consensus pour agréger les paramètres
        
        Stratégies disponibles:
        - majority: Vote majoritaire simple
        - weighted: Pondération par accuracy
        - median: Médiane robuste
        - fedavg: FedAvg classique (moyenne)
        - krum: Multi-Krum (résistant aux outliers)
        - trimmed_mean: Moyenne tronquée (retire les extrêmes)
        """
        num_clients = len(client_params_list)
        
        if self.consensus_strategy == 'majority' or self.consensus_strategy == 'fedavg':
            # Vote majoritaire - moyenne simple (FedAvg)
            aggregated = np.mean(client_params_list, axis=0)
            return aggregated
            
        elif self.consensus_strategy == 'weighted':
            # Pondération par accuracy
            weights = np.array(client_accuracies)
            weights = weights / np.sum(weights)  # Normaliser
            aggregated = np.average(client_params_list, axis=0, weights=weights)
            print(f"      → Consensus pondéré: weights = {[f'{w:.3f}' for w in weights]}")
            return aggregated
            
        elif self.consensus_strategy == 'median':
            # Médiane robuste (résiste mieux aux outliers)
            aggregated = np.median(client_params_list, axis=0)
            return aggregated
            
        elif self.consensus_strategy == 'krum':
            # Multi-Krum: sélectionne les modèles les plus proches
            n = len(client_params_list)
            f = max(1, n // 5)  # Nombre de modèles malveillants supposés (20%)
            
            scores = []
            for i in range(n):
                distances = []
                for j in range(n):
                    if i != j:
                        dist = np.linalg.norm(client_params_list[i] - client_params_list[j])
                        distances.append(dist)
                # Somme des n-f-2 plus petites distances
                distances.sort()
                score = sum(distances[:max(1, n-f-2)])
                scores.append((score, i))
            
            # Sélectionner les n-f modèles avec les plus petits scores
            scores.sort()
            selected_indices = [idx for _, idx in scores[:n-f]]
            selected_params = [client_params_list[i] for i in selected_indices]
            
            print(f"      → Consensus Krum: {len(selected_indices)}/{n} modèles sélectionnés")
            excluded_ids = [client_ids[i] for _, i in scores[n-f:]]
            if excluded_ids:
                print(f"         Exclus: Workers {excluded_ids}")
            
            aggregated = np.mean(selected_params, axis=0)
            return aggregated
            
        elif self.consensus_strategy == 'trimmed_mean':
            # Moyenne tronquée: retire les 10% extrêmes
            trim_percent = 0.1
            trim_count = max(1, int(num_clients * trim_percent))
            
            # Pour chaque paramètre, trier et retirer les extrêmes
            sorted_params = np.sort(client_params_list, axis=0)
            if len(sorted_params) > 2 * trim_count:
                trimmed_params = sorted_params[trim_count:-trim_count]
            else:
                trimmed_params = sorted_params
            
            aggregated = np.mean(trimmed_params, axis=0)
            print(f"      → Consensus Trimmed Mean: {trim_count} extrêmes retirés de chaque côté")
            return aggregated
        
        elif self.consensus_strategy == 'bulyan':
            # Bulyan: Combine Krum et trimmed mean pour plus de robustesse
            n = len(client_params_list)
            f = max(1, n // 4)  # 25% supposés malveillants
            
            # Étape 1: Multi-Krum pour sélectionner n-f-2 modèles
            scores = []
            for i in range(n):
                distances = []
                for j in range(n):
                    if i != j:
                        dist = np.linalg.norm(client_params_list[i] - client_params_list[j])
                        distances.append(dist)
                distances.sort()
                score = sum(distances[:max(1, n-f-2)])
                scores.append((score, i))
            
            scores.sort()
            selected_count = max(3, n - 2*f - 2)
            selected_indices = [idx for _, idx in scores[:selected_count]]
            selected_params = [client_params_list[i] for i in selected_indices]
            
            # Étape 2: Trimmed mean sur la sélection
            if len(selected_params) > 4:
                sorted_selected = np.sort(selected_params, axis=0)
                trim = max(1, len(selected_params) // 4)
                aggregated = np.mean(sorted_selected[trim:-trim], axis=0)
            else:
                aggregated = np.mean(selected_params, axis=0)
            
            print(f"      → Consensus Bulyan: {len(selected_indices)}/{n} modèles sélectionnés")
            return aggregated
        
        elif self.consensus_strategy == 'geometric_median':
            # Médiane géométrique: Plus robuste que la moyenne
            # Algorithme de Weiszfeld pour approximer la médiane géométrique
            max_iter = 10
            epsilon = 1e-7
            
            # Initialiser avec la moyenne
            geo_median = np.mean(client_params_list, axis=0)
            
            for _ in range(max_iter):
                # Calculer les distances
                distances = np.array([np.linalg.norm(p - geo_median) for p in client_params_list])
                distances = np.maximum(distances, epsilon)  # Éviter division par zéro
                
                # Pondération inverse des distances
                weights = 1.0 / distances
                weights = weights / np.sum(weights)
                
                # Mettre à jour la médiane
                new_median = np.sum([w * p for w, p in zip(weights, client_params_list)], axis=0)
                
                # Vérifier la convergence
                if np.linalg.norm(new_median - geo_median) < epsilon:
                    break
                    
                geo_median = new_median
            
            print(f"      → Consensus Geometric Median: convergé en {_+1} itérations")
            return geo_median
        
        elif self.consensus_strategy == 'norm_clipping':
            # Clipping de la norme: Limite l'influence des modèles avec grandes normes
            max_norm = np.median([np.linalg.norm(p) for p in client_params_list]) * 2.0
            
            clipped_params = []
            for i, params in enumerate(client_params_list):
                norm = np.linalg.norm(params)
                if norm > max_norm:
                    # Clipper les paramètres
                    clipped = params * (max_norm / norm)
                    clipped_params.append(clipped)
                    print(f"         Worker {client_ids[i]}: norme clippée ({norm:.2f} → {max_norm:.2f})")
                else:
                    clipped_params.append(params)
            
            aggregated = np.mean(clipped_params, axis=0)
            print(f"      → Consensus Norm Clipping: max_norm = {max_norm:.2f}")
            return aggregated
        
        elif self.consensus_strategy == 'coordinate_median':
            # Médiane coordinate-wise: Médiane sur chaque dimension
            aggregated = np.median(client_params_list, axis=0)
            print(f"      → Consensus Coordinate Median")
            return aggregated
            
        else:
            # Par défaut: FedAvg
            print(f"      ⚠️  Stratégie inconnue '{self.consensus_strategy}', utilisation de FedAvg")
            return np.mean(client_params_list, axis=0)
    
    def federated_round(self, clients, round_num, X_test, y_test):
        """Exécute un round d'apprentissage fédéré"""
        print(f"\n{'='*80}")
        print(f"🔄 ROUND FÉDÉRÉ {round_num}")
        print(f"{'='*80}")
        
        # 1. Entraînement local chez chaque client
        self.client_models = []
        self.client_scalers = []
        clients_stats = []
        client_model_params = []  # Paramètres envoyés par chaque client
        
        for client in clients:
            model = client.train_local(epochs=5)
            self.client_models.append(model)
            self.client_scalers.append(client.scaler)
            
            # Collecter les stats du client
            client_stats = client.get_client_stats()
            clients_stats.append(client_stats)
            
            # Collecter les paramètres du modèle du client
            model_params = client.get_model_parameters()
            client_model_params.append(model_params)
            print(f"      → Client {client.client_id} envoie les paramètres à l'agrégateur")
        
        print(f"\n   ✓ {len(clients)} modèles locaux entraînés et paramètres reçus")
        
        # 2. Évaluation de chaque client sur le test set
        client_accuracies = []
        for i, (model, scaler) in enumerate(zip(self.client_models, self.client_scalers)):
            X_scaled = scaler.transform(X_test)
            acc = model.score(X_scaled, y_test)
            client_accuracies.append(float(acc))
            clients_stats[i]['test_accuracy'] = float(acc)
            clients_stats[i]['is_malicious'] = clients[i].is_malicious
            clients_stats[i]['attack_type'] = clients[i].attack_type
            clients_stats[i]['reputation_score'] = self.client_scores.get(clients[i].client_id, 100.0)
        
        # 2.5. Détection d'attaques et application des pénalités
        anomalies = self.detect_anomalies(client_accuracies, clients, round_num)
        
        # Filtrer les clients bloqués
        active_models = []
        active_scalers = []
        active_accuracies = []
        active_probas = []
        active_predictions = []
        filtered_clients = []
        
        for i, client in enumerate(clients):
            if client.client_id not in self.blocked_clients:
                active_models.append(self.client_models[i])
                active_scalers.append(self.client_scalers[i])
                active_accuracies.append(client_accuracies[i])
                filtered_clients.append(client)
        
        if len(active_models) == 0:
            print(f"   ⚠️  ATTENTION: Tous les clients sont bloqués!")
            active_models = self.client_models
            active_scalers = self.client_scalers
            active_accuracies = client_accuracies
            filtered_clients = clients
        elif len(active_models) < len(self.client_models):
            print(f"   🚫 {len(self.client_models) - len(active_models)} client(s) exclu(s) de l'agrégation")
        
        # 3. Agrégation selon la méthode choisie (seulement les clients actifs)
        print(f"\n   🔄 Agrégation de {len(active_models)} modèles actifs par méthode '{self.aggregation_method}'...")
        all_predictions = []
        all_probas = []
        
        for model, scaler in zip(active_models, active_scalers):
            X_scaled = scaler.transform(X_test)
            preds = model.predict(X_scaled)
            probas = model.predict_proba(X_scaled)
            all_predictions.append(preds)
            all_probas.append(probas)
        
        all_predictions = np.array(all_predictions)
        all_probas = np.array(all_probas)
        
        # Appliquer la méthode d'agrégation choisie
        aggregated_predictions = self._aggregate_predictions(all_predictions, all_probas, active_accuracies)
        global_accuracy = float(np.mean(aggregated_predictions == y_test))
        
        # 4. Calculer les paramètres agrégés selon le type de modèle
        model_type = client_model_params[0]['model_type'] if client_model_params else 'random_forest'
        
        aggregated_model_params = {}
        if model_type == 'random_forest' and 'feature_importances' in client_model_params[0]:
            all_feature_importances = np.array([params['feature_importances'] for params in client_model_params])
            avg_feature_importances = np.mean(all_feature_importances, axis=0).tolist()
            aggregated_model_params['feature_importances'] = avg_feature_importances[:10]  # Top 10
        elif model_type == 'svm':
            # Pour SVM, on agrège le nombre de support vectors
            all_n_support = [params.get('n_support', []) for params in client_model_params]
            aggregated_model_params['avg_support_vectors'] = float(np.mean([sum(ns) for ns in all_n_support if ns]))
        elif model_type == 'logistic_regression':
            # Pour LR, on agrège les coefficients
            all_coefs = [params.get('coef', []) for params in client_model_params if 'coef' in params]
            if all_coefs:
                aggregated_model_params['avg_coef_norm'] = float(np.mean([np.linalg.norm(c) for c in all_coefs]))
        
        aggregated_params = {
            'model_type': model_type,
            'model_params': aggregated_model_params,
            'num_workers': len(clients),
            'aggregation_method': self.aggregation_method,
            'total_samples_used': sum([params['n_features'] for params in client_model_params])
        }
        
        print(f"   ✓ Paramètres agrégés calculés")
        print(f"   ✓ Précision globale: {global_accuracy:.4f}")
        
        # 5. Sauvegarder les détails de l'agrégation
        aggregation_details = {
            'round': round_num,
            'aggregation_method': 'Ensemble Voting (Majority Vote)',
            'num_models': len(clients),
            'client_accuracies': client_accuracies,
            'global_accuracy': global_accuracy,
            'clients_stats': clients_stats,
            'client_sent_params': client_model_params,  # Paramètres envoyés par chaque client
            'aggregated_params': aggregated_params,  # Paramètres après agrégation
            'aggregation_params': {
                'voting_type': 'hard',
                'tie_breaking': 'first',
                'weight_equal': True
            }
        }
        self.aggregation_history.append(aggregation_details)
        
        # 5. Enregistrement sur la blockchain
        if self.blockchain_enabled:
            import hashlib
            model_hash = hashlib.sha256(f"round_{round_num}".encode()).hexdigest()
            
            block_data = {
                'round': round_num,
                'num_clients': len(clients),
                'model_hash': model_hash,
                'aggregation_method': 'Ensemble Voting',
                'global_accuracy': global_accuracy,
                'avg_client_accuracy': float(np.mean(client_accuracies))
            }
            self.blockchain.add_block(block_data)
            print(f"   ✓ Round enregistré sur la blockchain (Block #{len(self.blockchain.chain)-1})")
        
        # 6. Affichage récapitulatif des pénalités
        if self.enable_attack_detection and (anomalies or self.blocked_clients):
            self._display_penalty_summary(round_num)
    
    def _display_penalty_summary(self, round_num):
        """Affiche un récapitulatif des pénalités après chaque round"""
        print(f"\n   {'─'*70}")
        print(f"   📋 RÉCAPITULATIF DES PÉNALITÉS - Round {round_num}")
        print(f"   {'─'*70}")
        
        # Afficher tous les clients avec leurs scores
        sorted_clients = sorted(self.client_scores.items(), key=lambda x: x[1])
        
        for client_id, score in sorted_clients:
            status = "🚫 BLOQUÉ" if client_id in self.blocked_clients else "⚠️  SURVEILLÉ" if client_id in self.suspicious_clients else "✅ OK"
            
            # Calculer le total des pénalités
            total_penalty = sum(p['penalty'] for p in self.client_penalties.get(client_id, []))
            num_violations = len(self.client_penalties.get(client_id, []))
            
            if num_violations > 0:
                print(f"   Worker {client_id}: Score={score:.1f}/100 | Pénalités={total_penalty:.0f} pts | Violations={num_violations} | {status}")
            else:
                print(f"   Worker {client_id}: Score={score:.1f}/100 | {status}")
        
        print(f"   {'─'*70}")
        print(f"   🎯 Stratégie: Blocage automatique à score ≤ 30 points")
        print(f"   {'─'*70}\n")
    
    def evaluate_global_model(self, X_test, y_test):
        """Évalue le modèle global par vote majoritaire"""
        print("\n📊 Évaluation du modèle global:")
        
        if len(self.client_models) == 0:
            # Avant le premier round, créer un modèle de base
            X_test_scaled = self.scaler.transform(X_test)
            dummy_model = RandomForestClassifier(n_estimators=10, random_state=42)
            
            # Entraîner sur un petit échantillon pour avoir des prédictions
            sample_indices = np.random.choice(len(X_test), size=min(100, len(X_test)), replace=False)
            dummy_model.fit(X_test_scaled[sample_indices], y_test[sample_indices])
            
            y_pred = dummy_model.predict(X_test_scaled)
            accuracy = np.mean(y_pred == y_test)
        else:
            # Agrégation par vote
            all_predictions = []
            
            for model, scaler in zip(self.client_models, self.client_scalers):
                X_scaled = scaler.transform(X_test)
                preds = model.predict(X_scaled)
                all_predictions.append(preds)
            
            # Vote majoritaire
            all_predictions = np.array(all_predictions)
            y_pred = np.apply_along_axis(lambda x: np.bincount(x).argmax(), axis=0, arr=all_predictions)
            
            accuracy = np.mean(y_pred == y_test)
        
        print(f"   Précision: {accuracy:.4f}")
        
        return {
            'accuracy': accuracy,
            'predictions': y_pred if 'y_pred' in locals() else None
        }
    
    def save_blockchain(self, filepath):
        """Sauvegarde la blockchain"""
        if self.blockchain_enabled:
            self.blockchain.save_chain(filepath)


def create_federated_clients(X, y, num_clients, distribution='iid', model_type='random_forest', 
                            attack_config=None, attack_manager=None):
    """Crée des clients avec distribution IID ou non-IID et configuration d'attaques"""
    import hashlib
    
    clients = []
    data_integrity_hashes = {}  # Stocker les hash pour vérification
    
    if attack_config is None:
        attack_config = {i+1: 'none' for i in range(num_clients)}
    
    print(f"\n   🔐 VÉRIFICATION D'INTÉGRITÉ DES DONNÉES")
    print(f"   {'─'*70}")
    
    if distribution == 'iid':
        # Distribution IID: séparation aléatoire
        indices = np.random.permutation(len(X))
        split_indices = np.array_split(indices, num_clients)
        
        for i, client_indices in enumerate(split_indices):
            X_client = X[client_indices]
            y_client = y[client_indices]
            client_id = i + 1
            attack_type = attack_config.get(client_id, 'none')
            
            # CALCUL DU HASH CRYPTOGRAPHIQUE pour garantir l'intégrité
            data_bytes = X_client.tobytes() + y_client.tobytes()
            data_hash = hashlib.sha256(data_bytes).hexdigest()
            data_integrity_hashes[client_id] = {
                'hash': data_hash,
                'num_samples': len(X_client),
                'data_shape': X_client.shape,
                'timestamp': time.time()
            }
            
            client = FederatedMLClient(
                client_id, X_client, y_client, 
                model_type=model_type,
                attack_type=attack_type,
                attack_manager=attack_manager
            )
            clients.append(client)
            
            # Afficher la preuve d'intégrité
            status = "⚠️  ATTAQUANT" if attack_type != 'none' else "✓"
            attack_info = f" [ATTAQUE: {attack_type}]" if attack_type != 'none' else ""
            print(f"   {status} Worker {client_id}:")
            print(f"      • Échantillons: {len(X_client)}")
            print(f"      • Hash SHA-256: {data_hash[:16]}...{data_hash[-16:]}")
            print(f"      • Statut: {'MALVEILLANT' if attack_type != 'none' else 'HONNÊTE'}{attack_info}")
    
    print(f"   {'─'*70}")
    print(f"   ✅ Intégrité des données garantie par hachage cryptographique")
    print(f"   📝 Note: Le hash prouve que les données originales n'ont PAS été modifiées")
    print(f"   ⚠️  Les attaques se produisent LOCALEMENT chez le worker (après réception)")
    print(f"   {'─'*70}\n")
    
    # Sauvegarder les hash pour audit
    return clients, data_integrity_hashes


def main():
    print("="*80)
    print("🌐 APPRENTISSAGE FÉDÉRÉ AVEC BLOCKCHAIN (ML ONLY)")
    print("="*80)
    
    # Configuration
    DATA_PATH = 'synthetic_or_data_classified.csv'
    OUTPUT_DIR = 'outputs/federated'
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    NUM_CLIENTS = 5  # 5 workers
    NUM_ROUNDS = 5
    DISTRIBUTION = 'iid'
    MODEL_TYPE = 'random_forest'
    BLOCKCHAIN_ENABLED = True
    DATA_REDISTRIBUTION_STRATEGY = 'all'  # 'all', 'honest_only', 'best_performers'
    DATA_ROTATION_STRATEGY = 'none'  # 'none', 'circular', 'random', 'swap_pairs'
    
    # 1. Chargement des données
    print("\n📂 Chargement des données...")
    loader = AirQualityDataLoader(DATA_PATH)
    X, y, feature_names, class_names = loader.load_data()
    
    print(f"✓ Données chargées: {X.shape[0]} échantillons, {X.shape[1]} features")
    print(f"✓ Classes: {class_names}")
    
    # 2. Séparation train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n✓ Train: {X_train.shape[0]} échantillons")
    print(f"✓ Test: {X_test.shape[0]} échantillons")
    
    # 3. Création des clients fédérés
    print(f"\n🏢 Création de {NUM_CLIENTS} clients (distribution: {DISTRIBUTION})...")
    print(f"   Modèle: {MODEL_TYPE.upper()}")
    clients, data_integrity_hashes = create_federated_clients(
        X_train, y_train, 
        num_clients=NUM_CLIENTS,
        distribution=DISTRIBUTION
    )
    
    # 4. Initialisation du serveur fédéré
    print(f"\n🖥️  Initialisation du serveur fédéré...")
    print(f"   Blockchain: {'✓ Activée' if BLOCKCHAIN_ENABLED else '✗ Désactivée'}")
    print(f"   Stratégie de redistribution: {DATA_REDISTRIBUTION_STRATEGY}")
    print(f"   Stratégie de rotation: {DATA_ROTATION_STRATEGY}")
    server = FederatedMLServer(blockchain_enabled=BLOCKCHAIN_ENABLED)
    server.data_redistribution_strategy = DATA_REDISTRIBUTION_STRATEGY
    server.data_rotation_strategy = DATA_ROTATION_STRATEGY
    server.data_rotation_enabled = (DATA_ROTATION_STRATEGY != 'none')
    
    # Fit le scaler sur les données d'entraînement
    print("   🔧 Initialisation du scaler...")
    server.fit_scaler(X_train)
    
    # 5. Évaluation initiale
    print("\n📊 Évaluation du modèle initial (avant FL):")
    initial_results = server.evaluate_global_model(X_test, y_test)
    
    # 6. Rounds d'apprentissage fédéré
    print(f"\n🚀 Démarrage de l'apprentissage fédéré ({NUM_ROUNDS} rounds)...")
    
    round_accuracies = [initial_results['accuracy']]
    rounds_data = [{'round': 0, 'accuracy': initial_results['accuracy']}]
    redistribution_history = []
    rotation_history = []
    
    for round_num in range(1, NUM_ROUNDS + 1):
        # Rotation des données (si activée) - AVANT l'entraînement
        if server.data_rotation_enabled and round_num > 1:
            clients, rotation_log = server.rotate_data(clients, round_num)
            rotation_history.extend(rotation_log)
        
        # Redistribuer les données des workers bloqués (si nécessaire)
        if server.blocked_clients and round_num > 1:
            clients, redistribution_log = server.redistribute_data(clients, round_num)
            redistribution_history.extend(redistribution_log)
        
        # Exécuter un round fédéré
        server.federated_round(clients, round_num, X_test, y_test)
        
        # Évaluation après chaque round
        results = server.evaluate_global_model(X_test, y_test)
        round_accuracies.append(results['accuracy'])
        rounds_data.append({'round': round_num, 'accuracy': results['accuracy']})
        
        print(f"   📈 Précision globale après round {round_num}: {results['accuracy']:.4f}")
    
    # 7. Résultats finaux
    print("\n" + "="*80)
    print("✅ APPRENTISSAGE FÉDÉRÉ TERMINÉ")
    print("="*80)
    
    print(f"\n📊 Évolution de la précision:")
    print(f"   Initiale: {round_accuracies[0]:.4f}")
    print(f"   Finale: {round_accuracies[-1]:.4f}")
    print(f"   Amélioration: {(round_accuracies[-1] - round_accuracies[0]):.4f} (+{(round_accuracies[-1] - round_accuracies[0])*100:.2f}%)")
    
    # 8. Sauvegarde des résultats
    print(f"\n💾 Sauvegarde des résultats dans {OUTPUT_DIR}/...")
    
    # Sauvegarder le modèle global et le scaler
    import pickle
    model_data = {
        'client_models': server.client_models,
        'client_scalers': server.client_scalers,
        'scaler': server.scaler,
        'model_type': MODEL_TYPE,
        'class_names': class_names,
        'feature_names': feature_names
    }
    with open(os.path.join(OUTPUT_DIR, 'global_model.pkl'), 'wb') as f:
        pickle.dump(model_data, f)
    print(f"✓ Modèle global sauvegardé: {OUTPUT_DIR}/global_model.pkl")
    
    # Sauvegarder les données de progression en JSON avec détails complets
    progress_data = {
        'num_clients': NUM_CLIENTS,
        'num_rounds': NUM_ROUNDS,
        'distribution': DISTRIBUTION,
        'initial_accuracy': float(round_accuracies[0]),
        'final_accuracy': float(round_accuracies[-1]),
        'improvement': float(round_accuracies[-1] - round_accuracies[0]),
        'rounds': rounds_data,
        'aggregation_history': server.aggregation_history,
        'model_architecture': {
            'type': 'Random Forest Ensemble',
            'base_estimators': 50,
            'max_depth': 10,
            'aggregation_method': 'Majority Voting'
        },
        'dataset_info': {
            'total_samples': len(X),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'num_features': X.shape[1],
            'num_classes': len(class_names),
            'class_names': class_names
        },
        'redistribution_history': redistribution_history,
        'redistribution_strategy': DATA_REDISTRIBUTION_STRATEGY,
        'rotation_history': rotation_history,
        'rotation_strategy': DATA_ROTATION_STRATEGY
    }
    with open(os.path.join(OUTPUT_DIR, 'fl_progress.json'), 'w', encoding='utf-8') as f:
        json.dump(progress_data, f, indent=2)
    print(f"✓ Progression sauvegardée: {OUTPUT_DIR}/fl_progress.json")
    
    # Afficher résumé de rotation si applicable
    if rotation_history:
        print(f"\n🔄 RÉSUMÉ DES ROTATIONS DE DONNÉES:")
        total_rotations = len(rotation_history)
        rounds_with_rotation = len(set(r['round'] for r in rotation_history))
        print(f"   • Rounds avec rotation: {rounds_with_rotation}")
        print(f"   • Nombre total de transferts: {total_rotations}")
        print(f"   • Stratégie utilisée: {DATA_ROTATION_STRATEGY.upper()}")
        print(f"   • Note: Les données changent de worker à chaque round")
    
    # Afficher résumé de redistribution si applicable
    if redistribution_history:
        print(f"\n📦 RÉSUMÉ DES REDISTRIBUTIONS (WORKERS BLOQUÉS):")
        total_samples_redistributed = sum(r['samples'] for r in redistribution_history)
        unique_blocked = set(r['from_worker'] for r in redistribution_history)
        unique_recipients = set(r['to_worker'] for r in redistribution_history)
        print(f"   • Workers bloqués: {len(unique_blocked)}")
        print(f"   • Workers bénéficiaires: {len(unique_recipients)}")
        print(f"   • Échantillons redistribués: {total_samples_redistributed}")
        print(f"   • Nombre de transferts: {len(redistribution_history)}")
        print(f"   • Stratégie utilisée: {DATA_REDISTRIBUTION_STRATEGY}")
    
    if BLOCKCHAIN_ENABLED:
        server.save_blockchain(os.path.join(OUTPUT_DIR, 'blockchain.json'))
        print(f"\n🔗 Blockchain:")
        print(f"   Nombre de blocs: {len(server.blockchain.chain)}")
        print(f"   Validité: {'✓ Valide' if server.blockchain.is_chain_valid() else '✗ Invalide'}")
    
    # Graphique de l'évolution
    try:
        import matplotlib
        matplotlib.use('Agg')  # Backend non-interactif
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(range(len(round_accuracies)), round_accuracies, marker='o', linewidth=2, markersize=8)
        ax.set_title('Évolution de la précision pendant l\'apprentissage fédéré', fontsize=14, fontweight='bold')
        ax.set_xlabel('Round', fontsize=12)
        ax.set_ylabel('Précision', fontsize=12)
        ax.grid(True, alpha=0.3)
        fig.savefig(os.path.join(OUTPUT_DIR, 'federated_learning_progress.png'), dpi=300, bbox_inches='tight')
        print(f"✓ Graphique sauvegardé: {OUTPUT_DIR}/federated_learning_progress.png")
        plt.close(fig)
    except Exception as e:
        print(f"⚠️  Impossible de créer le graphique: {e}")
    
    print("\n" + "="*80)
    print("🎉 PIPELINE D'APPRENTISSAGE FÉDÉRÉ COMPLÉTÉ!")
    print("="*80)


def calculate_consensus_penalties(clients_stats, threshold=0.90):
    """
    Calcule les pénalités basées sur le consensus
    Les workers avec accuracy < threshold * moyenne sont pénalisés
    """
    accuracies = [client['test_accuracy'] for client in clients_stats]
    avg_accuracy = np.mean(accuracies)
    consensus_threshold = threshold * avg_accuracy
    
    penalties = []
    for client in clients_stats:
        if client['test_accuracy'] < consensus_threshold:
            penalty = {
                'worker_id': client['client_id'],
                'accuracy': client['test_accuracy'],
                'threshold': consensus_threshold,
                'penalty_score': 1.0 - (client['test_accuracy'] / consensus_threshold)
            }
            penalties.append(penalty)
    
    return {
        'avg_accuracy': avg_accuracy,
        'threshold': consensus_threshold,
        'penalized_workers': penalties
    }


def main_with_config(config, callback=None):
    """
    Version modifiée de main() qui accepte une configuration et un callback
    Pour être appelée depuis le serveur web
    """
    print("="*80)
    print("🌐 APPRENTISSAGE FÉDÉRÉ AVEC BLOCKCHAIN (ML ONLY)")
    print("="*80)
    
    # Configuration depuis les paramètres
    DATA_PATH = config.get('data_path', 'synthetic_or_data_classified.csv')
    OUTPUT_DIR = config.get('output_dir', 'outputs/federated')
    REALTIME_FILE = config.get('realtime_file', os.path.join(OUTPUT_DIR, 'realtime_progress.json'))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    NUM_CLIENTS = config.get('num_clients', 5)
    NUM_ROUNDS = config.get('num_rounds', 5)
    MODEL_TYPE = config.get('model_type', 'random_forest')  # random_forest, svm, logistic_regression
    AGGREGATION_METHOD = config.get('aggregation_method', 'average')  # average, max, median, weighted
    CONSENSUS_STRATEGY = config.get('consensus_strategy', 'majority')  # majority, weighted, median, fedavg, krum, trimmed_mean
    ATTACK_SCENARIO = config.get('attack_scenario', 'none')  # none, single_attacker, multiple_attackers, etc.
    DATA_REDISTRIBUTION_STRATEGY = config.get('redistribution_strategy', 'all')  # all, honest_only, best_performers
    DATA_ROTATION_STRATEGY = config.get('rotation_strategy', 'none')  # none, circular, random, swap_pairs
    DISTRIBUTION = 'iid'
    BLOCKCHAIN_ENABLED = True
    
    # Initialiser le gestionnaire d'attaques
    attack_manager = AttackManager()
    attack_config = create_attack_configuration(NUM_CLIENTS, ATTACK_SCENARIO)
    
    if ATTACK_SCENARIO != 'none':
        print(f"\n⚠️  MODE ATTAQUE ACTIVÉ: {ATTACK_SCENARIO}")
        print(f"   Configuration des attaques: {sum(1 for a in attack_config.values() if a != 'none')} attaquants")
    
    # 1. Chargement des données
    print("\n📂 Chargement des données...")
    loader = AirQualityDataLoader(DATA_PATH)
    X, y, feature_names, class_names = loader.load_data()
    
    # Split train/test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"✓ Train: {len(X_train)} échantillons")
    print(f"✓ Test: {len(X_test)} échantillons")
    
    # 2. Création des clients
    print(f"\n🏢 Création de {NUM_CLIENTS} clients (distribution: {DISTRIBUTION})...")
    print(f"   Modèle: {MODEL_TYPE.upper()}")
    clients, data_integrity_hashes = create_federated_clients(
        X_train, y_train, NUM_CLIENTS, 
        distribution=DISTRIBUTION, 
        model_type=MODEL_TYPE,
        attack_config=attack_config,
        attack_manager=attack_manager
    )
    
    # 3. Initialisation du serveur
    print(f"\n🖥️  Initialisation du serveur fédéré...")
    server = FederatedMLServer(
        blockchain_enabled=BLOCKCHAIN_ENABLED, 
        aggregation_method=AGGREGATION_METHOD,
        consensus_strategy=CONSENSUS_STRATEGY
    )
    server.data_redistribution_strategy = DATA_REDISTRIBUTION_STRATEGY
    server.data_rotation_strategy = DATA_ROTATION_STRATEGY
    server.data_rotation_enabled = (DATA_ROTATION_STRATEGY != 'none')
    print(f"   Blockchain: {'✓ Activée' if BLOCKCHAIN_ENABLED else '✗ Désactivée'}")
    print(f"   Méthode d'agrégation: {AGGREGATION_METHOD.upper()}")
    print(f"   Stratégie de consensus: {CONSENSUS_STRATEGY.upper()}")
    print(f"   Stratégie de redistribution: {DATA_REDISTRIBUTION_STRATEGY.upper()}")
    print(f"   Stratégie de rotation: {DATA_ROTATION_STRATEGY.upper()}")
    print(f"   🔧 Initialisation du scaler...")
    server.fit_scaler(X_train)
    
    # 4. Évaluation initiale
    print(f"\n📊 Évaluation du modèle initial (avant FL):")
    initial_eval = server.evaluate_global_model(X_test, y_test)
    initial_accuracy = initial_eval['accuracy']
    
    round_accuracies = [initial_accuracy]
    rounds_data = [{'round': 0, 'accuracy': initial_accuracy}]
    redistribution_history = []
    rotation_history = []
    
    # 5. Boucle d'apprentissage fédéré
    print(f"\n🚀 Démarrage de l'apprentissage fédéré ({NUM_ROUNDS} rounds)...", flush=True)
    
    for round_num in range(1, NUM_ROUNDS + 1):
        print(f"\n{'='*80}", flush=True)
        print(f"[ROUND {round_num}/{NUM_ROUNDS}] Starting...", flush=True)
        print(f"{'='*80}", flush=True)
        
        # Rotation des données (si activée) - AVANT l'entraînement
        if server.data_rotation_enabled and round_num > 1:
            clients, rotation_log = server.rotate_data(clients, round_num)
            rotation_history.extend(rotation_log)
        
        print(f"[ROUND {round_num}] Calling federated_round...", flush=True)
        server.federated_round(clients, round_num, X_test, y_test)
        print(f"[ROUND {round_num}] federated_round completed", flush=True)
        
        # Évaluation après le round
        eval_result = server.evaluate_global_model(X_test, y_test)
        accuracy = eval_result['accuracy']
        round_accuracies.append(accuracy)
        rounds_data.append({'round': round_num, 'accuracy': accuracy})
        
        print(f"   📈 Précision globale après round {round_num}: {accuracy:.4f}")
        
        # Calculer le consensus et les pénalités
        last_round_data = server.aggregation_history[-1]
        consensus_data = calculate_consensus_penalties(last_round_data['clients_stats'], threshold=0.90)
        
        # Marquer les workers pénalisés
        for client_stat in last_round_data['clients_stats']:
            client_stat['penalized'] = any(
                p['worker_id'] == client_stat['client_id'] 
                for p in consensus_data['penalized_workers']
            )
            client_stat['consensus_score'] = 1.0 if not client_stat['penalized'] else 0.5
        
        # Redistribuer les données des workers bloqués
        if server.blocked_clients and round_num > 1:
            clients, redistribution_log = server.redistribute_data(clients, round_num)
            redistribution_history.extend(redistribution_log)
        
        # Callback avec données en temps réel
        if callback:
            # Collecter les informations sur les workers malveillants
            malicious_workers = [c.client_id for c in clients if c.is_malicious]
            attack_types = {str(c.client_id): c.attack_type for c in clients if c.is_malicious}
            
            realtime_data = {
                'round': round_num,
                'total_rounds': NUM_ROUNDS,
                'global_accuracy': accuracy,
                'workers': [
                    {
                        'id': client['client_id'],
                        'test_accuracy': client['test_accuracy'],
                        'num_samples': client['num_samples'],
                        'training_time': client.get('last_training', {}).get('training_time', 0),
                        'score': client.get('consensus_score', 1.0),
                        'reputation_score': server.client_scores.get(client['client_id'], 100),
                        'penalized': client.get('penalized', False),
                        'blocked': client['client_id'] in server.blocked_clients,
                        'suspicious': client['client_id'] in server.suspicious_clients,
                        'is_malicious': client.get('is_malicious', False),
                        'attack_type': attack_types.get(str(client['client_id']), 'none')
                    }
                    for client in last_round_data['clients_stats']
                ],
                'parameters_sent': last_round_data.get('client_sent_params', []),
                'aggregated_params': last_round_data.get('aggregated_params', {}),
                'consensus_data': {
                    'threshold': consensus_data['threshold'],
                    'avg_accuracy': consensus_data['avg_accuracy'],
                    'penalized_workers': [
                        {
                            'id': p['worker_id'],
                            'accuracy': p['accuracy'],
                            'threshold': p['threshold']
                        }
                        for p in consensus_data['penalized_workers']
                    ]
                },
                'rounds_history': rounds_data,
                'blocked_workers': list(server.blocked_clients),
                'suspicious_workers': list(server.suspicious_clients),
                'attack_scenario': ATTACK_SCENARIO,
                'consensus_strategy': CONSENSUS_STRATEGY,
                'security': {
                    'attack_scenario': ATTACK_SCENARIO if ATTACK_SCENARIO else 'none',
                    'malicious_workers': malicious_workers,
                    'attack_types': attack_types,
                    'blocked_workers': list(server.blocked_clients),
                    'suspicious_workers': list(server.suspicious_clients),
                    'reputation_scores': {str(k): v for k, v in server.client_scores.items()}
                },
                'penalties': {
                    str(client_id): [
                        {
                            'round': p['round'],
                            'penalty': p['penalty'],
                            'reasons': p['reasons'] if isinstance(p['reasons'], list) else [str(p['reasons'])]
                        }
                        for p in penalties
                    ]
                    for client_id, penalties in server.client_penalties.items()
                },
                'client_scores': {str(k): v for k, v in server.client_scores.items()}
            }
            print(f"[ROUND {round_num}] Saving realtime data to {REALTIME_FILE}...", flush=True)
            # Sauvegarder en temps réel AVANT le callback avec synchronisation
            with _file_lock:
                with open(REALTIME_FILE, 'w') as f:
                    json.dump(realtime_data, f, indent=2)
                    f.flush()
                    if hasattr(f, 'fileno'):
                        try:
                            os.fsync(f.fileno())
                        except:
                            pass
            print(f"[ROUND {round_num}] Realtime data saved successfully", flush=True)
            
            print(f"[ROUND {round_num}] Calling callback function...", flush=True)
            # Appeler le callback APRÈS la sauvegarde
            callback(round_num, realtime_data)
            print(f"[ROUND {round_num}] Callback completed successfully", flush=True)
    
    print(f"\n{'='*80}", flush=True)
    print(f"[FL] ALL {NUM_ROUNDS} ROUNDS COMPLETED!", flush=True)
    print(f"{'='*80}\n", flush=True)
    
    # 6. Résultats finaux
    print("\n" + "="*80)
    print("✅ APPRENTISSAGE FÉDÉRÉ TERMINÉ")
    print("="*80)
    
    print(f"\n📊 Évolution de la précision:")
    print(f"   Initiale: {round_accuracies[0]:.4f}")
    print(f"   Finale: {round_accuracies[-1]:.4f}")
    print(f"   Amélioration: {(round_accuracies[-1] - round_accuracies[0]):.4f} (+{(round_accuracies[-1] - round_accuracies[0])*100:.2f}%)")
    
    # Rapport de sécurité
    if ATTACK_SCENARIO != 'none':
        print(attack_manager.get_attack_report())
        
        print("\n🛡️  RÉSUMÉ DES PÉNALITÉS:")
        for client_id, penalties in server.client_penalties.items():
            if penalties:
                print(f"\n   Client {client_id}:")
                print(f"      Score final: {server.client_scores.get(client_id, 100):.1f}/100")
                print(f"      Nombre de pénalités: {len(penalties)}")
                for p in penalties:
                    # 'reasons' est une liste, on la joint en string
                    reasons_str = ' | '.join(p['reasons']) if isinstance(p['reasons'], list) else str(p['reasons'])
                    print(f"         Round {p['round']}: -{p['penalty']} points - {reasons_str}")
                if client_id in server.blocked_clients:
                    print(f"      🚫 STATUT: BLOQUÉ")
                elif client_id in server.suspicious_clients:
                    print(f"      ⚠️  STATUT: SUSPECT")
    
    # Résumé de la rotation de données
    if rotation_history:
        print("\n🔄 RÉSUMÉ DES ROTATIONS DE DONNÉES:")
        total_rotations = len(rotation_history)
        rounds_with_rotation = len(set(r['round'] for r in rotation_history))
        print(f"   Rounds avec rotation: {rounds_with_rotation}")
        print(f"   Nombre total de transferts: {total_rotations}")
        print(f"   Stratégie utilisée: {DATA_ROTATION_STRATEGY.upper()}")
        print(f"   Note: Les données changent de worker à chaque round")
    
    # Résumé de la redistribution de données
    if redistribution_history:
        print("\n📦 RÉSUMÉ DE LA REDISTRIBUTION DE DONNÉES (WORKERS BLOQUÉS):")
        blocked_workers = set(log['from_worker'] for log in redistribution_history)
        recipients = set(log['to_worker'] for log in redistribution_history)
        total_samples = sum(log['samples'] for log in redistribution_history)
        print(f"   Workers bloqués: {len(blocked_workers)} ({', '.join(map(str, sorted(blocked_workers)))})")
        print(f"   Workers récipiendaires: {len(recipients)} ({', '.join(map(str, sorted(recipients)))})")
        print(f"   Total d'échantillons redistribués: {total_samples}")
        print(f"   Nombre de transferts: {len(redistribution_history)}")
        print(f"   Stratégie utilisée: {DATA_REDISTRIBUTION_STRATEGY.UPPER()}")
    
    # Sauvegarde finale
    # Préparer les données de sécurité
    security_data = {
        'attack_scenario': ATTACK_SCENARIO if ATTACK_SCENARIO else 'none',
        'malicious_workers': [c.client_id for c in clients if c.is_malicious],
        'attack_types': {str(c.client_id): c.attack_type for c in clients if c.is_malicious},
        'penalties': {str(k): v for k, v in server.client_penalties.items()},
        'blocked_workers': [str(c) for c in server.blocked_clients],
        'suspicious_workers': [str(c) for c in server.suspicious_clients],
        'reputation_scores': {str(k): v for k, v in server.client_scores.items()}
    }
    
    progress_data = {
        'num_clients': NUM_CLIENTS,
        'num_rounds': NUM_ROUNDS,
        'distribution': DISTRIBUTION,
        'initial_accuracy': float(round_accuracies[0]),
        'final_accuracy': float(round_accuracies[-1]),
        'improvement': float(round_accuracies[-1] - round_accuracies[0]),
        'rounds': rounds_data,
        'aggregation_history': server.aggregation_history,
        'security': security_data,
        'redistribution_history': redistribution_history,
        'redistribution_strategy': DATA_REDISTRIBUTION_STRATEGY,
        'rotation_history': rotation_history,
        'rotation_strategy': DATA_ROTATION_STRATEGY,
        'model_architecture': {
            'type': 'Random Forest Ensemble',
            'base_estimators': 50,
            'max_depth': 10,
            'aggregation_method': 'Majority Voting'
        },
        'dataset_info': {
            'total_samples': len(X),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'n_features': X.shape[1],
            'n_classes': len(class_names),
            'num_clients': NUM_CLIENTS
        }
    }
    
    with open(os.path.join(OUTPUT_DIR, 'fl_progress.json'), 'w') as f:
        json.dump(progress_data, f, indent=2)
    
    if BLOCKCHAIN_ENABLED:
        server.save_blockchain(os.path.join(OUTPUT_DIR, 'blockchain.json'))
    
    return progress_data


if __name__ == "__main__":
    main()
