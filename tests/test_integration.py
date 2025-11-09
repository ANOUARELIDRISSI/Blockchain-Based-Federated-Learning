"""
Tests d'intégration
Vérifie que tous les composants fonctionnent ensemble
"""

import pytest
import numpy as np
import sys
import json
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from federated_learning_ml import FederatedMLClient, aggregate_parameters
from attack_scenarios import create_attack_configuration, AttackManager
from src.blockchain import Blockchain

class TestFederatedLearningIntegration:
    """Tests d'intégration de l'apprentissage fédéré"""
    
    @pytest.fixture
    def setup_clients(self):
        """Configure des clients pour les tests"""
        np.random.seed(42)
        
        # Données simulées
        X_full = np.random.rand(300, 8)
        y_full = np.random.randint(0, 3, 300)
        
        # Diviser entre 3 clients
        clients = []
        for i in range(3):
            start = i * 100
            end = (i + 1) * 100
            
            client = FederatedMLClient(
                client_id=i,
                X_data=X_full[start:end],
                y_data=y_full[start:end],
                model_type='random_forest'
            )
            clients.append(client)
        
        return clients
    
    def test_full_federated_round(self, setup_clients):
        """Test d'un round complet d'apprentissage fédéré"""
        clients = setup_clients
        
        # Chaque client entraîne son modèle
        all_params = []
        for client in clients:
            params = client.train()
            assert params is not None, f"Client {client.client_id} n'a pas de params"
            all_params.append(params)
        
        # Agrégation
        global_params = aggregate_parameters(all_params, method='average')
        
        assert global_params is not None, "Agrégation a échoué"
        assert len(global_params) > 0, "Params globaux vides"
        
        # Mise à jour des clients
        for client in clients:
            client.update_model(global_params)
            
        print("✅ Round fédéré complet réussi")
    
    def test_federated_with_attacks(self, setup_clients):
        """Test d'apprentissage fédéré avec attaques"""
        clients = setup_clients
        
        # Configuration d'attaque
        attack_config = {
            0: {'type': 'poisoned_data', 'severity': 'medium'}
        }
        manager = AttackManager(attack_config)
        
        # Client 0 est attaqué
        X_attacked, y_attacked = manager.apply_data_attack(
            0, 
            clients[0].X_data.copy(), 
            clients[0].y_data.copy()
        )
        
        clients[0].X_data = X_attacked
        clients[0].y_data = y_attacked
        
        # Entraînement
        all_params = []
        for client in clients:
            params = client.train()
            all_params.append(params)
        
        # L'agrégation devrait toujours fonctionner
        global_params = aggregate_parameters(all_params, method='average')
        assert global_params is not None
        
        print("✅ Apprentissage fédéré avec attaques réussi")

class TestBlockchainIntegration:
    """Tests d'intégration de la blockchain"""
    
    def test_blockchain_records_training(self):
        """Test que la blockchain enregistre l'entraînement"""
        blockchain = Blockchain()
        
        # Simuler des données d'entraînement
        training_data = {
            'round': 1,
            'accuracy': 0.95,
            'num_clients': 3,
            'model_type': 'random_forest'
        }
        
        blockchain.add_block(training_data)
        
        assert len(blockchain.chain) == 2, "Devrait avoir genesis + 1 block"
        assert blockchain.is_chain_valid(), "Blockchain devrait être valide"
        
        last_block = blockchain.chain[-1]
        assert last_block.data['accuracy'] == 0.95
    
    def test_blockchain_detects_tampering(self):
        """Test que la blockchain détecte les modifications"""
        blockchain = Blockchain()
        
        blockchain.add_block({'data': 'test1'})
        blockchain.add_block({'data': 'test2'})
        
        # Tenter de modifier un block
        blockchain.chain[1].data = {'data': 'modified'}
        
        # La chaîne devrait être invalide
        assert not blockchain.is_chain_valid(), \
            "Blockchain devrait détecter la modification"

class TestEndToEndScenario:
    """Tests de scénarios complets de bout en bout"""
    
    def test_complete_training_scenario(self):
        """Test d'un scénario complet : données → entraînement → blockchain"""
        np.random.seed(42)
        
        # 1. Créer des clients
        num_clients = 3
        X_full = np.random.rand(300, 8)
        y_full = np.random.randint(0, 3, 300)
        
        clients = []
        for i in range(num_clients):
            start = i * 100
            end = (i + 1) * 100
            client = FederatedMLClient(
                i, 
                X_full[start:end], 
                y_full[start:end],
                'random_forest'
            )
            clients.append(client)
        
        # 2. Configuration d'attaque
        attack_config = create_attack_configuration('light_poisoning', num_clients)
        manager = AttackManager(attack_config)
        
        # 3. Blockchain
        blockchain = Blockchain()
        
        # 4. Round d'entraînement
        all_params = []
        for client in clients:
            # Appliquer attaque si nécessaire
            X, y = manager.apply_data_attack(
                client.client_id,
                client.X_data.copy(),
                client.y_data.copy()
            )
            
            if not np.array_equal(X, client.X_data):
                print(f"⚠️  Client {client.client_id} est attaqué")
            
            # Entraîner
            params = client.train()
            
            # Appliquer attaque modèle si nécessaire
            params = manager.apply_model_attack(client.client_id, params)
            
            all_params.append(params)
        
        # 5. Agrégation
        global_params = aggregate_parameters(all_params, method='average')
        
        # 6. Enregistrer dans blockchain
        round_data = {
            'round': 1,
            'num_clients': num_clients,
            'attacks_detected': len(attack_config),
            'aggregation': 'average'
        }
        blockchain.add_block(round_data)
        
        # 7. Vérifications
        assert global_params is not None, "Agrégation échouée"
        assert len(blockchain.chain) == 2, "Block non ajouté"
        assert blockchain.is_chain_valid(), "Blockchain invalide"
        
        print("✅ Scénario complet réussi !")
        print(f"   - {num_clients} clients créés")
        print(f"   - {len(attack_config)} attaques configurées")
        print(f"   - 1 round d'entraînement complété")
        print(f"   - Blockchain valide avec {len(blockchain.chain)} blocks")

class TestDataConsistency:
    """Tests de cohérence des données entre composants"""
    
    def test_parameter_shapes_consistent(self):
        """Vérifie que les paramètres ont des shapes cohérentes"""
        np.random.seed(42)
        X = np.random.rand(100, 8)
        y = np.random.randint(0, 3, 100)
        
        models = ['random_forest', 'gradient_boosting', 'adaboost']
        param_lengths = {}
        
        for model_type in models:
            client = FederatedMLClient(1, X, y, model_type)
            params = client.train()
            param_lengths[model_type] = len(params)
        
        # Tous devraient avoir des paramètres
        assert all(length > 0 for length in param_lengths.values())
        
        print(f"✅ Shapes cohérentes: {param_lengths}")
    
    def test_aggregation_preserves_shape(self):
        """Vérifie que l'agrégation préserve la shape"""
        params1 = np.random.rand(100)
        params2 = np.random.rand(100)
        params3 = np.random.rand(100)
        
        aggregated = aggregate_parameters([params1, params2, params3], 'average')
        
        assert len(aggregated) == 100, "Agrégation devrait préserver la longueur"

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
