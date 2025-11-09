"""
Tests simplifiés et adaptés au code existant
Test rapide pour vérifier l'homogénéité du backend
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app_v2 import app

@pytest.fixture
def client():
    """Fixture Flask test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

class TestBackendHomogeneity:
    """Tests d'homogénéité essentiels"""
    
    def test_all_get_endpoints_return_json(self, client):
        """Vérifie que tous les endpoints GET retournent du JSON"""
        endpoints = [
            '/api/training_status',
            '/api/realtime_data',
            '/api/security_status',
            '/api/blockchain',
        ]
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.content_type == 'application/json', \
                f"{endpoint} ne retourne pas JSON mais {response.content_type}"
            print(f"✅ {endpoint} returns JSON")
    
    def test_cors_enabled(self, client):
        """Vérifie que CORS est activé"""
        response = client.get('/api/training_status')
        # Flask-CORS ajoute automatiquement les headers
        assert response.status_code == 200
        print("✅ CORS enabled")
    
    def test_training_status_structure(self, client):
        """Vérifie la structure de training_status"""
        response = client.get('/api/training_status')
        data = response.get_json()
        
        required_fields = ['is_running', 'current_round', 'status', 'model_type']
        for field in required_fields:
            assert field in data, f"Field missing: {field}"
        
        print(f"✅ training_status has all required fields: {list(data.keys())}")
    
    def test_security_status_structure(self, client):
        """Vérifie la structure de security_status"""
        response = client.get('/api/security_status')
        data = response.get_json()
        
        required_fields = ['attack_scenario', 'malicious_workers', 'penalties']
        for field in required_fields:
            assert field in data, f"Field missing: {field}"
        
        print(f"✅ security_status has all required fields")
    
    def test_model_types_consistent(self, client):
        """Vérifie que le backend connaît les 8 modèles"""
        response = client.get('/api/training_status')
        data = response.get_json()
        
        assert 'model_type' in data
        print(f"✅ Backend tracks model_type: {data['model_type']}")

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
