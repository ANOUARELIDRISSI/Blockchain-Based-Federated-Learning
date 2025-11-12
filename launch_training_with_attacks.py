"""
Lancer un entraînement avec attaques et vérifier les pénalités
"""
import requests
import time
import json

BASE_URL = "http://localhost:5000"

# Lancer l'entraînement avec attaques
config = {
    "num_workers": 5,
    "num_rounds": 2,
    "model_type": "random_forest",
    "aggregation_method": "average",
    "consensus_strategy": "krum",
    "attack_scenario": "diverse_attacks"
}

print("🚀 Lancement de l'entraînement avec attaques...")
response = requests.post(f"{BASE_URL}/api/start_training", json=config)
print(f"Statut: {response.status_code}")

# Attendre que l'entraînement se termine
print("\n⏳ Attente de la fin de l'entraînement...")
for i in range(30):
    time.sleep(2)
    status_resp = requests.get(f"{BASE_URL}/api/training_status")
    status = status_resp.json()
    
    if status.get('current_round', 0) > 0:
        print(f"   Round {status.get('current_round')}/{status.get('total_rounds', 0)} en cours...")
    
    if status.get('status') == 'completed':
        print("\n✅ Entraînement terminé!")
        break

# Attendre un peu pour être sûr que les fichiers sont écrits
time.sleep(3)

# Vérifier les pénalités
print("\n🔍 Vérification des pénalités dans le fichier...")
import sys
sys.path.append('tests')
from check_penalties_data import check_penalties
check_penalties()
