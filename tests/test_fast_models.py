"""
Test optimisé de tous les modèles avec attaques
Teste uniquement les modèles rapides (2 workers, 2 rounds)
"""

import requests
import time
import json

BASE_URL = "http://localhost:5000"

# Modèles rapides uniquement (SVM exclu car trop lent)
MODELS = [
    'random_forest',
    'logistic_regression',
    'gradient_boosting',
    'adaboost',
    'bagging',
]

# Configuration des attaques
ATTACK_SCENARIOS = [
    'none',
    'light_poisoning',
    'diverse_attacks'
]

def wait_for_backend_ready():
    """Attend que le backend soit prêt"""
    print("⏳ Attente que le backend soit prêt...")
    max_retries = 10
    for i in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/api/training_status", timeout=2)
            status = response.json()
            if not status['is_running']:
                print("✅ Backend prêt\n")
                return True
        except:
            pass
        time.sleep(2)
        print(f"   Tentative {i+1}/{max_retries}...", end='\r')
    return False

def test_model_with_attack(model_type, attack_scenario):
    """Test un modèle avec un scénario d'attaque"""
    print(f"\n{'='*80}")
    print(f"🧪 Test: {model_type.upper()} avec attaque '{attack_scenario}'")
    print(f"{'='*80}")
    
    # Attendre que le backend soit prêt
    if not wait_for_backend_ready():
        print("❌ Backend non disponible")
        return False
    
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
    max_wait = 180  # 3 minutes max
    start_time = time.time()
    last_round = 0
    
    while time.time() - start_time < max_wait:
        try:
            status_response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
            status = status_response.json()
            
            # Afficher progression si le round change
            if status['current_round'] != last_round:
                last_round = status['current_round']
                print(f"   📍 Round {last_round}/{status['total_rounds']} en cours...")
            
            if not status['is_running']:
                if status['status'] == 'completed':
                    elapsed = time.time() - start_time
                    print(f"✅ Entraînement terminé en {elapsed:.1f}s")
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
                        print(f"   - Workers malveillants: {len(security_data['malicious_workers'])}")
                        print(f"   - Attaques détectées: {len([p for p in security_data['penalties'].values() if p['violations'] > 0])}")
                    
                    return True
                    
                elif status['status'] == 'error':
                    print(f"❌ Erreur pendant l'entraînement: {status.get('error', 'Unknown')}")
                    return False
                else:
                    print(f"⚠️  Status inattendu: {status['status']}")
                    return False
            
            time.sleep(3)
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur lors de la vérification du status: {e}")
            return False
    
    print(f"⏱️  Timeout atteint ({max_wait}s) - Le modèle est probablement trop lent")
    return False

def main():
    """Test de tous les modèles avec attaques"""
    print("=" * 80)
    print("🚀 TEST COMPLET - MODÈLES RAPIDES AVEC ATTAQUES")
    print("=" * 80)
    print(f"📊 Configuration:")
    print(f"   - {len(MODELS)} modèles ML (modèles rapides uniquement)")
    print(f"   - 2 workers")
    print(f"   - 2 rounds")
    print(f"   - {len(ATTACK_SCENARIOS)} scénarios d'attaque")
    print(f"   - Total: {len(MODELS)} × {len(ATTACK_SCENARIOS)} = {len(MODELS) * len(ATTACK_SCENARIOS)} tests")
    print()
    
    # Vérifier que le backend est accessible
    print("🔍 Vérification du backend...")
    try:
        response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
        if response.status_code == 200:
            print("✅ Backend accessible")
            data = response.json()
            if data['is_running']:
                print("⚠️  Un entraînement est en cours, attente...")
                wait_for_backend_ready()
        else:
            print(f"⚠️  Backend répond mais status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend non accessible: {e}")
        print(f"   Assurez-vous que le serveur tourne sur {BASE_URL}")
        return
    
    # Résultats
    results = {
        'total': 0,
        'success': 0,
        'failed': 0,
        'details': [],
        'timings': {}
    }
    
    start_all = time.time()
    
    # Test de chaque modèle avec différentes attaques
    for model in MODELS:
        model_start = time.time()
        model_success = 0
        
        for attack in ATTACK_SCENARIOS:
            results['total'] += 1
            
            test_start = time.time()
            success = test_model_with_attack(model, attack)
            test_duration = time.time() - test_start
            
            if success:
                results['success'] += 1
                model_success += 1
                results['details'].append({
                    'model': model,
                    'attack': attack,
                    'status': 'SUCCESS',
                    'duration': test_duration
                })
                print(f"   ⏱️  Durée du test: {test_duration:.1f}s")
            else:
                results['failed'] += 1
                results['details'].append({
                    'model': model,
                    'attack': attack,
                    'status': 'FAILED',
                    'duration': test_duration
                })
            
            # Pause entre les tests
            time.sleep(2)
        
        model_duration = time.time() - model_start
        results['timings'][model] = {
            'duration': model_duration,
            'success_rate': f"{model_success}/{len(ATTACK_SCENARIOS)}"
        }
        print(f"\n⏱️  Temps total pour {model}: {model_duration:.1f}s")
    
    total_duration = time.time() - start_all
    
    # Afficher le résumé
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    print(f"\nTotal: {results['total']} tests en {total_duration:.1f}s")
    print(f"✅ Succès: {results['success']}")
    print(f"❌ Échecs: {results['failed']}")
    print(f"📈 Taux de réussite: {results['success']/results['total']*100:.1f}%")
    
    print("\n📋 Détails par modèle:")
    for model in MODELS:
        model_results = [r for r in results['details'] if r['model'] == model]
        success_count = sum(1 for r in model_results if r['status'] == 'SUCCESS')
        total_count = len(model_results)
        status_icon = "✅" if success_count == total_count else "⚠️"
        
        if model in results['timings']:
            timing = results['timings'][model]
            print(f"   {status_icon} {model:20s} → {success_count}/{total_count} tests | {timing['duration']:.1f}s")
        else:
            print(f"   {status_icon} {model:20s} → {success_count}/{total_count} tests")
    
    print("\n📋 Détails par attaque:")
    for attack in ATTACK_SCENARIOS:
        attack_results = [r for r in results['details'] if r['attack'] == attack]
        success_count = sum(1 for r in attack_results if r['status'] == 'SUCCESS')
        total_count = len(attack_results)
        status_icon = "✅" if success_count == total_count else "⚠️"
        print(f"   {status_icon} {attack:20s} → {success_count}/{total_count} tests réussis")
    
    # Performance moyenne par modèle
    print("\n⏱️  Performance moyenne par test:")
    for model in MODELS:
        model_results = [r for r in results['details'] if r['model'] == model and r['status'] == 'SUCCESS']
        if model_results:
            avg_time = sum(r['duration'] for r in model_results) / len(model_results)
            print(f"   {model:20s} → {avg_time:.1f}s/test moyen")
    
    # Sauvegarder les résultats
    results['total_duration'] = total_duration
    with open('test_results_optimized.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n💾 Résultats sauvegardés dans test_results_optimized.json")
    
    print("\n" + "=" * 80)
    if results['failed'] == 0:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
        print(f"✅ {len(MODELS)} modèles × {len(ATTACK_SCENARIOS)} attaques = {results['success']} tests réussis")
    else:
        print(f"⚠️  {results['failed']} test(s) ont échoué")
    print("=" * 80)

if __name__ == "__main__":
    main()
