"""
Test complet de tous les scénarios:
- 8 modèles ML
- 2 workers
- 2 rounds
- Avec attaques
"""

import requests
import time
import json

BASE_URL = "http://localhost:5000"

# Configuration des 8 modèles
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

# Configuration des attaques
ATTACK_SCENARIOS = [
    'none',
    'light_poisoning',
    'diverse_attacks'
]

def test_model_with_attack(model_type, attack_scenario):
    """Test un modèle avec un scénario d'attaque"""
    print(f"\n{'='*80}")
    print(f"🧪 Test: {model_type.upper()} avec attaque '{attack_scenario}'")
    print(f"{'='*80}")
    
    # Configuration
    config = {
        'num_workers': 2,
        'num_rounds': 2,
        'model_type': model_type,
        'attack_scenario': attack_scenario,
        'aggregation_method': 'average'
    }
    
    print(f"📋 Configuration:")
    print(f"   - Workers: {config['num_workers']}")
    print(f"   - Rounds: {config['num_rounds']}")
    print(f"   - Model: {config['model_type']}")
    print(f"   - Attack: {config['attack_scenario']}")
    
    # Lancer l'entraînement
    try:
        response = requests.post(f"{BASE_URL}/api/start_training", json=config, timeout=5)
        
        if response.status_code == 200:
            print("✅ Entraînement lancé avec succès")
        else:
            print(f"⚠️  Status code: {response.status_code}")
            print(f"   Response: {response.json()}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur lors du lancement: {e}")
        return False
    
    # Attendre la fin de l'entraînement
    print("⏳ Attente de la fin de l'entraînement...")
    max_wait = 120  # 2 minutes max
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        try:
            status_response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
            status = status_response.json()
            
            if not status['is_running']:
                if status['status'] == 'completed':
                    print(f"✅ Entraînement terminé !")
                    print(f"   - Rounds complétés: {status['current_round']}/{status['total_rounds']}")
                    
                    # Vérifier les données en temps réel
                    realtime_response = requests.get(f"{BASE_URL}/api/realtime_data", timeout=5)
                    realtime_data = realtime_response.json()
                    
                    if 'global_accuracy' in realtime_data:
                        print(f"   - Précision globale: {realtime_data['global_accuracy']:.2%}")
                    
                    # Vérifier la sécurité
                    security_response = requests.get(f"{BASE_URL}/api/security_status", timeout=5)
                    security_data = security_response.json()
                    
                    if security_data['malicious_workers']:
                        print(f"   - Workers malveillants détectés: {security_data['malicious_workers']}")
                        print(f"   - Pénalités: {security_data['penalties']}")
                    
                    return True
                    
                elif status['status'] == 'error':
                    print(f"❌ Erreur pendant l'entraînement: {status.get('error', 'Unknown')}")
                    return False
                else:
                    print(f"⚠️  Status inattendu: {status['status']}")
                    return False
            
            # Afficher la progression
            current = status['current_round']
            total = status['total_rounds']
            print(f"   Round {current}/{total}...", end='\r')
            
            time.sleep(2)
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur lors de la vérification du status: {e}")
            return False
    
    print(f"⏱️  Timeout atteint ({max_wait}s)")
    return False

def main():
    """Test de tous les modèles avec attaques"""
    print("=" * 80)
    print("🚀 TEST COMPLET - TOUS LES MODÈLES AVEC ATTAQUES")
    print("=" * 80)
    print(f"📊 Configuration:")
    print(f"   - 8 modèles ML")
    print(f"   - 2 workers")
    print(f"   - 2 rounds")
    print(f"   - 3 scénarios d'attaque")
    print(f"   - Total: {len(MODELS)} modèles × {len(ATTACK_SCENARIOS)} attaques = {len(MODELS) * len(ATTACK_SCENARIOS)} tests")
    print()
    
    # Vérifier que le backend est accessible
    print("🔍 Vérification du backend...")
    try:
        response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
        if response.status_code == 200:
            print("✅ Backend accessible\n")
        else:
            print(f"⚠️  Backend répond mais status code: {response.status_code}\n")
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend non accessible: {e}")
        print(f"   Assurez-vous que le serveur tourne sur {BASE_URL}")
        return
    
    # Résultats
    results = {
        'total': 0,
        'success': 0,
        'failed': 0,
        'details': []
    }
    
    # Test de chaque modèle avec différentes attaques
    for model in MODELS:
        for attack in ATTACK_SCENARIOS:
            results['total'] += 1
            
            success = test_model_with_attack(model, attack)
            
            if success:
                results['success'] += 1
                results['details'].append({
                    'model': model,
                    'attack': attack,
                    'status': 'SUCCESS'
                })
            else:
                results['failed'] += 1
                results['details'].append({
                    'model': model,
                    'attack': attack,
                    'status': 'FAILED'
                })
            
            # Pause entre les tests
            time.sleep(1)
    
    # Afficher le résumé
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    print(f"\nTotal: {results['total']} tests")
    print(f"✅ Succès: {results['success']}")
    print(f"❌ Échecs: {results['failed']}")
    print(f"📈 Taux de réussite: {results['success']/results['total']*100:.1f}%")
    
    print("\n📋 Détails par modèle:")
    for model in MODELS:
        model_results = [r for r in results['details'] if r['model'] == model]
        success_count = sum(1 for r in model_results if r['status'] == 'SUCCESS')
        total_count = len(model_results)
        status_icon = "✅" if success_count == total_count else "⚠️"
        print(f"   {status_icon} {model:20s} → {success_count}/{total_count} tests réussis")
    
    print("\n📋 Détails par attaque:")
    for attack in ATTACK_SCENARIOS:
        attack_results = [r for r in results['details'] if r['attack'] == attack]
        success_count = sum(1 for r in attack_results if r['status'] == 'SUCCESS')
        total_count = len(attack_results)
        status_icon = "✅" if success_count == total_count else "⚠️"
        print(f"   {status_icon} {attack:20s} → {success_count}/{total_count} tests réussis")
    
    # Sauvegarder les résultats
    with open('test_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n💾 Résultats sauvegardés dans test_results.json")
    
    print("\n" + "=" * 80)
    if results['failed'] == 0:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
    else:
        print(f"⚠️  {results['failed']} test(s) ont échoué")
    print("=" * 80)

if __name__ == "__main__":
    main()
