"""
Test simple pour vérifier les pénalités dans realtime_progress.json
"""
import json
import os

def check_penalties():
    """Vérifie si le fichier contient les pénalités"""
    filepath = "outputs/federated/realtime_progress.json"
    
    if not os.path.exists(filepath):
        print("❌ Fichier realtime_progress.json n'existe pas encore")
        print("   Lancez un entraînement d'abord!")
        return
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    print("="*70)
    print("CONTENU DU FICHIER REALTIME_PROGRESS.JSON")
    print("="*70)
    
    print(f"\n📊 Round: {data.get('round')}/{data.get('total_rounds')}")
    print(f"🎯 Précision globale: {data.get('global_accuracy', 0)*100:.2f}%")
    print(f"🛡️  Scénario d'attaque: {data.get('attack_scenario', 'none')}")
    print(f"🤝 Stratégie de consensus: {data.get('consensus_strategy', 'N/A')}")
    
    # Workers
    workers = data.get('workers', [])
    print(f"\n👥 Workers ({len(workers)}):")
    for w in workers:
        status_icon = "🚫" if w.get('blocked') else "⚠️" if w.get('penalized') else "✅"
        score = w.get('reputation_score', 100)
        print(f"   {status_icon} Worker {w['id']}: {w['test_accuracy']*100:.2f}% | Score: {score}/100")
    
    # Pénalités
    penalties = data.get('penalties', {})
    print(f"\n⚖️  PÉNALITÉS ({len(penalties)} workers pénalisés):")
    if penalties:
        for worker_id, penalty_list in penalties.items():
            total = sum(p['penalty'] for p in penalty_list)
            score = data.get('client_scores', {}).get(worker_id, 100)
            print(f"\n   Worker {worker_id}:")
            print(f"      Total pénalités: -{total} points")
            print(f"      Score actuel: {score}/100")
            print(f"      Violations: {len(penalty_list)}")
            for p in penalty_list:
                reasons = ', '.join(p['reasons']) if isinstance(p['reasons'], list) else p['reasons']
                print(f"         • Round {p['round']}: -{p['penalty']} pts ({reasons})")
    else:
        print("   ✅ Aucune pénalité (workers honnêtes)")
    
    # Workers bloqués
    blocked = data.get('blocked_workers', [])
    if blocked:
        print(f"\n🚫 Workers bloqués: {blocked}")
    
    # Workers suspects
    suspicious = data.get('suspicious_workers', [])
    if suspicious:
        print(f"⚠️  Workers suspects: {suspicious}")
    
    print("\n" + "="*70)
    
    # Vérifier que les pénalités sont bien présentes
    if 'penalties' in data:
        print("✅ Le champ 'penalties' est présent dans les données")
        print(f"✅ {len(penalties)} workers avec pénalités")
    else:
        print("❌ Le champ 'penalties' est MANQUANT!")
    
    if 'client_scores' in data:
        print("✅ Le champ 'client_scores' est présent")
    else:
        print("❌ Le champ 'client_scores' est MANQUANT!")

if __name__ == "__main__":
    check_penalties()
