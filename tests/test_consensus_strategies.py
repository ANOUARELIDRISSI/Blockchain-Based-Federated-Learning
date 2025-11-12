"""
Test rapide avec stratégies de consensus
2 workers, 2 rounds, avec attaques
"""

import requests
import time
import json

BASE_URL = "http://localhost:5000"

# Stratégies de consensus à tester
CONSENSUS_STRATEGIES = [
    'majority',      # Vote majoritaire simple (FedAvg)
    'weighted',      # Pondération par accuracy
    'median',        # Médiane robuste
    'krum',          # Multi-Krum (résistant aux attaques)
    'trimmed_mean',  # Moyenne tronquée
]

def wait_for_completion(max_wait=180):
    """Attend la fin de l'entraînement"""
    start = time.time()
    while time.time() - start < max_wait:
        try:
            response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
            status = response.json()
            
            if not status['is_running']:
                if status['status'] == 'completed':
                    return True, None
                elif status['status'] == 'error':
                    return False, status.get('error', 'Unknown error')
            
            time.sleep(3)
        except Exception as e:
            print(f"   Erreur: {e}")
            time.sleep(3)
    
    return False, "Timeout"

def test_consensus_strategy(consensus, model='random_forest', attack='diverse_attacks'):
    """Test une stratégie de consensus"""
    print(f"\n{'='*80}")
    print(f"🧪 Test: {consensus.upper()} | Model: {model} | Attack: {attack}")
    print(f"{'='*80}")
    
    config = {
        'num_workers': 2,
        'num_rounds': 2,
        'model_type': model,
        'consensus_strategy': consensus,
        'aggregation_method': 'average',
        'attack_scenario': attack
    }
    
    print(f"📋 Configuration: {config}")
    
    # Lancer l'entraînement
    try:
        response = requests.post(f"{BASE_URL}/api/start_training", json=config, timeout=5)
        
        if response.status_code != 200:
            print(f"❌ Échec du lancement: {response.status_code}")
            print(f"   {response.json()}")
            return False
            
        print("✅ Entraînement lancé")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False
    
    # Attendre la fin
    print("⏳ Attente de la fin...")
    success, error = wait_for_completion()
    
    if not success:
        print(f"❌ Échec: {error}")
        return False
    
    # Récupérer les résultats
    try:
        response = requests.get(f"{BASE_URL}/api/realtime_data", timeout=5)
        data = response.json()
        
        if 'global_accuracy' in data:
            accuracy = data['global_accuracy']
            print(f"✅ Entraînement terminé !")
            print(f"   📊 Précision: {accuracy:.2%}")
            print(f"   🔄 Rounds: {data.get('round', 0)}/{data.get('total_rounds', 0)}")
            
            # Vérifier les attaques détectées
            security_response = requests.get(f"{BASE_URL}/api/security_status", timeout=5)
            security = security_response.json()
            
            if security['malicious_workers']:
                print(f"   🛡️  Attaques détectées: {len(security['malicious_workers'])} workers malveillants")
                print(f"   ⚠️  Pénalités appliquées: {len(security['penalties'])} workers pénalisés")
            
            return True
        else:
            print("⚠️  Pas de données de précision")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des résultats: {e}")
        return False

def main():
    """Test de toutes les stratégies de consensus"""
    print("="*80)
    print("🚀 TEST DES STRATÉGIES DE CONSENSUS")
    print("="*80)
    print(f"📋 Configuration:")
    print(f"   - 2 workers")
    print(f"   - 2 rounds")
    print(f"   - Model: random_forest")
    print(f"   - Attack: diverse_attacks")
    print(f"   - {len(CONSENSUS_STRATEGIES)} stratégies de consensus")
    print()
    
    # Vérifier le backend
    print("🔍 Vérification du backend...")
    try:
        response = requests.get(f"{BASE_URL}/api/training_status", timeout=5)
        if response.status_code == 200:
            print("✅ Backend accessible\n")
        else:
            print(f"❌ Backend inaccessible: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Backend non accessible: {e}")
        print(f"   Lancez le serveur avec: python app_v2.py")
        return
    
    # Résultats
    results = []
    
    # Test de chaque stratégie
    for i, strategy in enumerate(CONSENSUS_STRATEGIES, 1):
        print(f"\n[{i}/{len(CONSENSUS_STRATEGIES)}] Test de la stratégie: {strategy.upper()}")
        
        success = test_consensus_strategy(strategy)
        
        results.append({
            'strategy': strategy,
            'success': success
        })
        
        # Pause entre les tests
        if i < len(CONSENSUS_STRATEGIES):
            print("\n⏸️  Pause de 2 secondes...")
            time.sleep(2)
    
    # Résumé
    print("\n" + "="*80)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*80)
    
    successful = sum(1 for r in results if r['success'])
    total = len(results)
    
    print(f"\n✅ Succès: {successful}/{total}")
    print(f"❌ Échecs: {total - successful}/{total}")
    print(f"📈 Taux de réussite: {successful/total*100:.1f}%")
    
    print("\n📋 Détail par stratégie:")
    for r in results:
        icon = "✅" if r['success'] else "❌"
        print(f"   {icon} {r['strategy']:20s}")
    
    # Sauvegarder
    with open('test_consensus_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n💾 Résultats sauvegardés dans test_consensus_results.json")
    
    print("\n" + "="*80)
    if successful == total:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
    else:
        print(f"⚠️  {total - successful} test(s) ont échoué")
    print("="*80)

if __name__ == "__main__":
    main()
