"""
Script de test pour vérifier la synchronisation en temps réel
"""
import requests
import time
import json

BASE_URL = "http://localhost:5000"

def test_realtime_sync():
    """Teste la synchronisation en temps réel avec attaques"""
    print("="*70)
    print("TEST DE SYNCHRONISATION EN TEMPS RÉEL")
    print("="*70)
    
    # Configuration avec attaques
    config = {
        "num_workers": 5,
        "num_rounds": 3,
        "model_type": "random_forest",
        "aggregation_method": "average",
        "consensus_strategy": "krum",
        "attack_scenario": "diverse_attacks"
    }
    
    print("\n1. Démarrage de l'entraînement avec attaques...")
    response = requests.post(f"{BASE_URL}/api/start_training", json=config)
    
    if response.status_code != 200:
        print(f"❌ Erreur de démarrage: {response.status_code}")
        return
    
    print("✅ Entraînement démarré")
    
    # Surveiller la progression
    print("\n2. Surveillance de la progression en temps réel...")
    last_round = 0
    completed = False
    
    for i in range(60):  # Max 60 secondes
        time.sleep(1)
        
        # Vérifier le statut
        status_resp = requests.get(f"{BASE_URL}/api/training_status")
        status = status_resp.json()
        
        if status.get('status') == 'completed' and not completed:
            completed = True
            print(f"\n🎉 Entraînement marqué comme terminé!")
            # Attendre encore 2 secondes pour être sûr que toutes les données sont sauvegardées
            time.sleep(2)
        
        # Charger les données en temps réel
        realtime_resp = requests.get(f"{BASE_URL}/api/realtime_data")
        
        if realtime_resp.status_code == 200:
            data = realtime_resp.json()
            current_round = data.get('round', 0)
            
            if current_round != last_round:
                print(f"\n📊 Round {current_round}/{data.get('total_rounds', 0)}")
                print(f"   Précision globale: {data.get('global_accuracy', 0)*100:.2f}%")
                
                # Afficher les workers
                workers = data.get('workers', [])
                if workers:
                    print(f"   Workers:")
                    for w in workers:
                        status_icon = "🚫" if w.get('blocked') else "⚠️" if w.get('penalized') else "✅"
                        score = w.get('reputation_score', 100)
                        print(f"      {status_icon} Worker {w['id']}: {w['test_accuracy']*100:.2f}% | Score: {score}/100")
                
                # Afficher les bloqués
                blocked = data.get('blocked_workers', [])
                if blocked:
                    print(f"   🚫 Workers bloqués: {blocked}")
                
                suspicious = data.get('suspicious_workers', [])
                if suspicious:
                    print(f"   ⚠️  Workers suspects: {suspicious}")
                
                # Afficher les pénalités
                penalties = data.get('penalties', {})
                if penalties:
                    print(f"   ⚖️  Pénalités appliquées:")
                    for worker_id, penalty_list in penalties.items():
                        total = sum(p['penalty'] for p in penalty_list)
                        print(f"      Worker {worker_id}: -{total} points ({len(penalty_list)} violations)")
                
                last_round = current_round
        
        # Vérifier si terminé et afficher le résumé
        if completed and not status.get('is_running', False):
            print(f"\n✅ Entraînement terminé!")
            print(f"\n📊 RÉSUMÉ FINAL:")
            
            # Charger les données finales
            final_resp = requests.get(f"{BASE_URL}/api/realtime_data")
            if final_resp.status_code == 200:
                final_data = final_resp.json()
                
                # Afficher le résumé des pénalités
                penalties = final_data.get('penalties', {})
                if penalties:
                    print(f"\n⚖️  PÉNALITÉS TOTALES:")
                    for worker_id, penalty_list in penalties.items():
                        total = sum(p['penalty'] for p in penalty_list)
                        score = final_data.get('client_scores', {}).get(worker_id, 100)
                        print(f"   Worker {worker_id}: -{total} points | Score final: {score}/100")
                        for p in penalty_list:
                            reasons = ', '.join(p['reasons']) if isinstance(p['reasons'], list) else p['reasons']
                            print(f"      • Round {p['round']}: -{p['penalty']} pts ({reasons})")
            
            break
    
    print("\n" + "="*70)
    print("TEST TERMINÉ")
    print("="*70)

if __name__ == "__main__":
    try:
        test_realtime_sync()
    except KeyboardInterrupt:
        print("\n\n❌ Test interrompu")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
