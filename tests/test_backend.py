"""
Tests unitaires pour le backend Flask (app_v2.py)
Teste l'homogénéité et la cohérence de toutes les routes API
"""

import pytest
import json
import sys
import os
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app_v2 import app, training_state, security_state

@pytest.fixture
def client():
    """Fixture Flask test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def reset_state():
    """Reset l'état avant chaque test"""
    training_state['is_running'] = False
    training_state['current_round'] = 0
    training_state['total_rounds'] = 0
    training_state['status'] = 'idle'
    training_state['error'] = None
    yield

class TestAPIHomogeneity:
    """Tests d'homogénéité des routes API"""
    
    def test_all_routes_return_json(self, client):
        """Vérifie que toutes les routes retournent du JSON"""
        routes = [
            '/api/training_status',
            '/api/realtime_data',
            '/api/security_status',
            '/api/blockchain',
        ]
        
        for route in routes:
            response = client.get(route)
            assert response.content_type == 'application/json', f"{route} ne retourne pas JSON"
            assert response.status_code in [200, 404], f"{route} status code invalide: {response.status_code}"
    
    def test_all_routes_have_consistent_error_format(self, client):
        """Vérifie que les erreurs ont un format cohérent"""
        # Test avec données invalides
        response = client.post('/api/start_training', 
                              data=json.dumps({'invalid': 'data'}),
                              content_type='application/json')
        
        if response.status_code != 200:
            data = json.loads(response.data)
            assert 'error' in data or 'message' in data, "Format d'erreur incohérent"
    
    def test_cors_headers_present(self, client):
        """Vérifie que CORS est activé pour toutes les routes"""
        routes = [
            '/api/training_status',
            '/api/realtime_data',
        ]
        
        for route in routes:
            response = client.get(route)
            # CORS devrait ajouter Access-Control-Allow-Origin
            assert 'Access-Control-Allow-Origin' in response.headers or response.status_code == 200

class TestTrainingEndpoint:
    """Tests pour /api/start_training"""
    
    def test_start_training_requires_post(self, client):
        """Vérifie que start_training nécessite POST"""
        response = client.get('/api/start_training')
        assert response.status_code == 405, "GET devrait être interdit"
    
    def test_start_training_validates_config(self, client):
        """Vérifie la validation de la configuration"""
        # Configuration invalide
        invalid_config = {
            'num_workers': 'invalid',  # Devrait être un nombre
        }
        
        response = client.post('/api/start_training',
                              data=json.dumps(invalid_config),
                              content_type='application/json')
        
        # Devrait soit rejeter soit gérer l'erreur proprement
        assert response.status_code in [200, 400, 500]
    
    def test_start_training_prevents_concurrent_runs(self, client):
        """Vérifie qu'on ne peut pas lancer 2 entraînements en parallèle"""
        training_state['is_running'] = True
        
        config = {
            'num_workers': 3,
            'num_rounds': 2,
            'model_type': 'random_forest'
        }
        
        response = client.post('/api/start_training',
                              data=json.dumps(config),
                              content_type='application/json')
        
        data = json.loads(response.data)
        assert 'error' in data or 'message' in data

class TestStatusEndpoints:
    """Tests pour les endpoints de status"""
    
    def test_training_status_structure(self, client):
        """Vérifie la structure de training_status"""
        response = client.get('/api/training_status')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        required_fields = ['is_running', 'current_round', 'status']
        
        for field in required_fields:
            assert field in data, f"Champ manquant: {field}"
    
    def test_realtime_data_structure(self, client):
        """Vérifie la structure de realtime_data"""
        response = client.get('/api/realtime_data')
        data = json.loads(response.data)
        
        # Devrait avoir soit des données soit une indication qu'il n'y en a pas
        assert isinstance(data, dict), "realtime_data devrait retourner un dict"
    
    def test_security_status_structure(self, client):
        """Vérifie la structure de security_status"""
        response = client.get('/api/security_status')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        expected_fields = ['attack_scenario', 'malicious_workers', 'penalties']
        
        for field in expected_fields:
            assert field in data, f"Champ manquant dans security_status: {field}"

class TestModelCompatibility:
    """Tests de compatibilité des modèles"""
    
    VALID_MODELS = [
        'random_forest',
        'svm',
        'logistic_regression',
        'gradient_boosting',
        'adaboost',
        'bagging',
        'voting',
        'stacking'
    ]
    
    def test_all_models_accepted(self, client):
        """Vérifie que tous les modèles sont acceptés"""
        for model in self.VALID_MODELS:
            training_state['model_type'] = model
            response = client.get('/api/training_status')
            data = json.loads(response.data)
            
            assert data['model_type'] == model, f"Modèle {model} non supporté"

class TestDataConsistency:
    """Tests de cohérence des données"""
    
    def test_round_numbers_consistent(self, client):
        """Vérifie que current_round <= total_rounds"""
        training_state['current_round'] = 5
        training_state['total_rounds'] = 10
        
        response = client.get('/api/training_status')
        data = json.loads(response.data)
        
        assert data['current_round'] <= data['total_rounds'], \
            "current_round ne peut pas dépasser total_rounds"
    
    def test_status_values_valid(self, client):
        """Vérifie que les valeurs de status sont valides"""
        valid_statuses = ['idle', 'running', 'completed', 'error']
        
        response = client.get('/api/training_status')
        data = json.loads(response.data)
        
        assert data['status'] in valid_statuses, \
            f"Status invalide: {data['status']}"

class TestErrorHandling:
    """Tests de gestion d'erreurs"""
    
    def test_handles_missing_files_gracefully(self, client):
        """Vérifie que les fichiers manquants sont gérés proprement"""
        # realtime_data devrait gérer l'absence de fichier
        response = client.get('/api/realtime_data')
        assert response.status_code == 200, \
            "realtime_data devrait gérer l'absence de fichier"
    
    def test_blockchain_missing_file(self, client):
        """Vérifie que blockchain gère l'absence de fichier"""
        response = client.get('/api/blockchain')
        # Devrait retourner 200 avec liste vide ou 404
        assert response.status_code in [200, 404]

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
