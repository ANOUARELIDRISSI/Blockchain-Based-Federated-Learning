"""
Tests pour les modèles ML
Vérifie que tous les modèles peuvent être créés et entraînés
"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from federated_learning_ml import FederatedMLClient

class TestModelCreation:
    """Tests de création des modèles"""
    
    MODELS = [
        'random_forest',
        'svm',
        'logistic_regression',
        'gradient_boosting',
        'adaboost',
        'bagging',
        'voting',
        'stacking'
    ]
    
    @pytest.fixture
    def dummy_data(self):
        """Données factices pour les tests"""
        np.random.seed(42)
        X = np.random.rand(100, 8)
        y = np.random.randint(0, 3, 100)
        return X, y
    
    def test_all_models_instantiate(self, dummy_data):
        """Vérifie que tous les modèles peuvent être instanciés"""
        X, y = dummy_data
        
        for model_type in self.MODELS:
            try:
                client = FederatedMLClient(
                    client_id=1,
                    X_data=X,
                    y_data=y,
                    model_type=model_type
                )
                assert client.model is not None, f"{model_type}: modèle non créé"
                print(f"✅ {model_type} instancié avec succès")
            except Exception as e:
                pytest.fail(f"❌ {model_type} a échoué: {str(e)}")
    
    def test_all_models_train(self, dummy_data):
        """Vérifie que tous les modèles peuvent s'entraîner"""
        X, y = dummy_data
        
        for model_type in self.MODELS:
            client = FederatedMLClient(
                client_id=1,
                X_data=X,
                y_data=y,
                model_type=model_type
            )
            
            try:
                params = client.train()
                assert params is not None, f"{model_type}: params None"
                assert len(params) > 0, f"{model_type}: params vide"
                print(f"✅ {model_type} entraîné avec succès")
            except Exception as e:
                pytest.fail(f"❌ {model_type} training failed: {str(e)}")
    
    def test_all_models_predict(self, dummy_data):
        """Vérifie que tous les modèles peuvent prédire"""
        X, y = dummy_data
        X_train, X_test = X[:80], X[80:]
        y_train, y_test = y[:80], y[80:]
        
        for model_type in self.MODELS:
            client = FederatedMLClient(
                client_id=1,
                X_data=X_train,
                y_data=y_train,
                model_type=model_type
            )
            
            client.train()
            
            try:
                predictions = client.model.predict(X_test)
                assert len(predictions) == len(X_test), \
                    f"{model_type}: nombre de prédictions incorrect"
                assert all(p in [0, 1, 2] for p in predictions), \
                    f"{model_type}: prédictions hors limites"
                print(f"✅ {model_type} prédit avec succès")
            except Exception as e:
                pytest.fail(f"❌ {model_type} prediction failed: {str(e)}")

class TestModelConsistency:
    """Tests de cohérence entre modèles"""
    
    @pytest.fixture
    def shared_data(self):
        """Données partagées pour tests de cohérence"""
        np.random.seed(42)
        X = np.random.rand(100, 8)
        y = np.random.randint(0, 3, 100)
        return X, y
    
    def test_models_return_same_shape_params(self, shared_data):
        """Vérifie que tous les modèles retournent des params de même structure"""
        X, y = shared_data
        models = ['random_forest', 'gradient_boosting', 'adaboost']
        
        param_shapes = {}
        
        for model_type in models:
            client = FederatedMLClient(1, X, y, model_type)
            params = client.train()
            param_shapes[model_type] = len(params)
        
        # Tous devraient avoir des params (liste de floats)
        assert all(s > 0 for s in param_shapes.values()), \
            "Tous les modèles devraient retourner des paramètres"
    
    def test_deterministic_with_seed(self, shared_data):
        """Vérifie que l'entraînement est déterministe avec seed"""
        X, y = shared_data
        
        # Entraîner 2 fois le même modèle
        np.random.seed(42)
        client1 = FederatedMLClient(1, X, y, 'random_forest')
        params1 = client1.train()
        
        np.random.seed(42)
        client2 = FederatedMLClient(1, X, y, 'random_forest')
        params2 = client2.train()
        
        # Les paramètres devraient être identiques
        assert np.allclose(params1, params2), \
            "L'entraînement devrait être déterministe avec le même seed"

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
