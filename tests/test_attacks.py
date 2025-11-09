"""
Tests pour les scénarios d'attaque
Vérifie que toutes les attaques fonctionnent correctement
"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from attack_scenarios import (
    PoisonedDataAttack,
    ModelPoisonAttack,
    LazyWorkerAttack,
    GradientInversionAttack,
    BypassAttack,
    AttackManager,
    create_attack_configuration
)

class TestIndividualAttacks:
    """Tests des attaques individuelles"""
    
    @pytest.fixture
    def dummy_data(self):
        """Données factices"""
        np.random.seed(42)
        X = np.random.rand(100, 8)
        y = np.random.randint(0, 3, 100)
        params = np.random.rand(50)
        return X, y, params
    
    def test_poisoned_data_attack(self, dummy_data):
        """Test de l'attaque par empoisonnement des données"""
        X, y, _ = dummy_data
        
        attack = PoisonedDataAttack(severity='medium')
        X_poison, y_poison = attack.apply_data_poisoning(X.copy(), y.copy())
        
        # Les données devraient être modifiées
        assert not np.array_equal(y, y_poison), "Les labels devraient être modifiés"
        
        # Environ 30% des labels devraient être changés (medium)
        diff_ratio = np.mean(y != y_poison)
        assert 0.2 < diff_ratio < 0.4, f"Ratio de changement incorrect: {diff_ratio}"
    
    def test_model_poison_attack(self, dummy_data):
        """Test de l'attaque par empoisonnement du modèle"""
        _, _, params = dummy_data
        
        attack = ModelPoisonAttack(noise_scale=5.0)
        poisoned_params = attack.apply_model_poisoning(params.copy())
        
        # Les paramètres devraient être modifiés
        assert not np.array_equal(params, poisoned_params), \
            "Les paramètres devraient être modifiés"
        
        # Le bruit devrait être significatif
        diff = np.abs(params - poisoned_params)
        assert np.mean(diff) > 0.1, "Le bruit devrait être significatif"
    
    def test_lazy_worker_attack(self, dummy_data):
        """Test de l'attaque du travailleur paresseux"""
        X, y, params = dummy_data
        
        attack = LazyWorkerAttack()
        
        # Test data poisoning (devrait juste retourner les données)
        X_lazy, y_lazy = attack.apply_data_poisoning(X.copy(), y.copy())
        assert np.array_equal(X, X_lazy), "Lazy worker ne devrait pas modifier X"
        assert np.array_equal(y, y_lazy), "Lazy worker ne devrait pas modifier y"
        
        # Test model poisoning (devrait retourner des zéros ou des valeurs aléatoires)
        lazy_params = attack.apply_model_poisoning(params.copy())
        # Les params devraient être différents (aléatoires)
        assert not np.array_equal(params, lazy_params)

class TestAttackManager:
    """Tests du gestionnaire d'attaques"""
    
    def test_attack_manager_creation(self):
        """Test de création du manager"""
        config = {
            1: {'type': 'poisoned_data', 'severity': 'light'},
            2: {'type': 'model_poison'},
            3: {'type': 'lazy_worker'}
        }
        
        manager = AttackManager(config)
        
        assert len(manager.attacks) == 3, "Devrait avoir 3 attaques"
        assert 1 in manager.attacks
        assert 2 in manager.attacks
        assert 3 in manager.attacks
    
    def test_attack_manager_apply_data(self):
        """Test de l'application d'attaques sur les données"""
        config = {
            1: {'type': 'poisoned_data', 'severity': 'medium'}
        }
        
        manager = AttackManager(config)
        
        X = np.random.rand(50, 8)
        y = np.random.randint(0, 3, 50)
        
        X_attacked, y_attacked = manager.apply_data_attack(1, X.copy(), y.copy())
        
        # Les données devraient être modifiées pour le client 1
        assert not np.array_equal(y, y_attacked)
    
    def test_attack_manager_no_attack(self):
        """Test sans attaque (client bénin)"""
        config = {
            1: {'type': 'poisoned_data'}
        }
        
        manager = AttackManager(config)
        
        X = np.random.rand(50, 8)
        y = np.random.randint(0, 3, 50)
        
        # Client 2 n'a pas d'attaque
        X_clean, y_clean = manager.apply_data_attack(2, X.copy(), y.copy())
        
        assert np.array_equal(X, X_clean), "Client bénin ne devrait pas être modifié"
        assert np.array_equal(y, y_clean), "Client bénin ne devrait pas être modifié"

class TestAttackConfigurations:
    """Tests des configurations d'attaques prédéfinies"""
    
    def test_create_attack_configuration_none(self):
        """Test configuration 'none'"""
        config = create_attack_configuration('none', num_workers=5)
        assert len(config) == 0, "Config 'none' devrait être vide"
    
    def test_create_attack_configuration_light(self):
        """Test configuration 'light_poisoning'"""
        config = create_attack_configuration('light_poisoning', num_workers=10)
        
        # Devrait avoir environ 20% de workers malveillants (2 sur 10)
        assert 1 <= len(config) <= 3, "Light poisoning devrait avoir 1-3 workers malveillants"
        
        # Vérifier que tous sont de type poisoned_data
        for worker_config in config.values():
            assert worker_config['type'] == 'poisoned_data'
    
    def test_create_attack_configuration_diverse(self):
        """Test configuration 'diverse_attacks'"""
        config = create_attack_configuration('diverse_attacks', num_workers=10)
        
        # Devrait avoir plusieurs types d'attaques
        attack_types = set(c['type'] for c in config.values())
        assert len(attack_types) > 1, "Diverse attacks devrait avoir plusieurs types"
    
    def test_create_attack_configuration_scales_with_workers(self):
        """Test que la config s'adapte au nombre de workers"""
        config_small = create_attack_configuration('light_poisoning', num_workers=5)
        config_large = create_attack_configuration('light_poisoning', num_workers=20)
        
        # Plus de workers = plus d'attaquants (environ 20%)
        assert len(config_large) > len(config_small)

class TestAttackDetection:
    """Tests de détection des attaques"""
    
    def test_severe_attack_detectable(self):
        """Vérifie que les attaques sévères sont détectables"""
        X = np.random.rand(100, 8)
        y = np.random.randint(0, 3, 100)
        
        attack = PoisonedDataAttack(severity='heavy')
        X_poison, y_poison = attack.apply_data_poisoning(X.copy(), y.copy())
        
        # Avec 50% de corruption, la différence devrait être significative
        diff_ratio = np.mean(y != y_poison)
        assert diff_ratio > 0.4, "Heavy attack devrait modifier >40% des données"
    
    def test_metadata_tracking(self):
        """Vérifie que les métadonnées d'attaque sont trackées"""
        attack = PoisonedDataAttack(severity='medium')
        
        X = np.random.rand(50, 8)
        y = np.random.randint(0, 3, 50)
        
        X_poison, y_poison = attack.apply_data_poisoning(X.copy(), y.copy())
        
        # Vérifier que l'attaque a des métadonnées
        assert hasattr(attack, 'severity')
        assert attack.severity == 'medium'

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
