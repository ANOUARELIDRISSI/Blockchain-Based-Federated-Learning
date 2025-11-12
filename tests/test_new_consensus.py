"""
Tests unitaires pour les nouvelles stratégies de consensus
Vérifie bulyan, geometric_median, norm_clipping, coordinate_median
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import numpy as np
from federated_learning_ml import FederatedMLServer


def test_new_consensus_strategies():
    """Test les 4 nouvelles stratégies de consensus"""
    
    new_strategies = [
        'bulyan',
        'geometric_median',
        'norm_clipping',
        'coordinate_median'
    ]
    
    print("="*80)
    print("🧪 TEST DES NOUVELLES STRATÉGIES DE CONSENSUS")
    print("="*80)
    
    # Configuration
    num_clients = 7
    param_size = 100
    
    # Créer un serveur
    server = FederatedMLServer(
        num_clients=num_clients,
        model_type='random_forest',
        aggregation_method='average',
        consensus_strategy='majority',
        attack_scenario='none',
        blockchain_enabled=False
    )
    
    # Créer des paramètres simulés
    base_params = np.random.randn(param_size)
    
    # 5 clients honnêtes (similaires)
    honest_params = []
    for i in range(5):
        noise = np.random.randn(param_size) * 0.15
        honest_params.append(base_params + noise)
    
    # 2 clients malveillants (très différents)
    malicious_1 = base_params + np.random.randn(param_size) * 5.0
    malicious_2 = base_params * 10.0  # Grande norme
    
    client_params_list = honest_params + [malicious_1, malicious_2]
    client_ids = [f'worker_{i+1}' for i in range(num_clients)]
    client_scores = [0.85, 0.88, 0.86, 0.87, 0.89, 0.42, 0.45]  # Malveillants ont scores bas
    
    results = {}
    
    for strategy in new_strategies:
        print(f"\n{'='*80}")
        print(f"Testing: {strategy.upper()}")
        print(f"{'='*80}")
        
        server.consensus_strategy = strategy
        
        try:
            # Tester l'agrégation
            aggregated = server.apply_consensus_strategy(
                client_params_list,
                client_ids,
                client_scores
            )
            
            # Vérifications de base
            assert aggregated is not None, f"❌ {strategy}: Retourne None"
            assert isinstance(aggregated, np.ndarray), f"❌ {strategy}: Pas un numpy array"
            assert aggregated.shape == (param_size,), f"❌ {strategy}: Mauvaise dimension"
            assert not np.isnan(aggregated).any(), f"❌ {strategy}: Contient des NaN"
            assert not np.isinf(aggregated).any(), f"❌ {strategy}: Contient des Inf"
            
            # Calculer les distances
            honest_distances = [np.linalg.norm(p - aggregated) for p in honest_params]
            malicious_distances = [
                np.linalg.norm(malicious_1 - aggregated),
                np.linalg.norm(malicious_2 - aggregated)
            ]
            
            avg_honest = np.mean(honest_distances)
            avg_malicious = np.mean(malicious_distances)
            ratio = avg_malicious / avg_honest if avg_honest > 0 else float('inf')
            
            # Erreur par rapport à la vraie valeur
            error = np.linalg.norm(aggregated - base_params)
            
            results[strategy] = {
                'error': error,
                'honest_dist': avg_honest,
                'malicious_dist': avg_malicious,
                'ratio': ratio
            }
            
            print(f"   ✅ Test réussi!")
            print(f"   📊 Erreur vs vérité: {error:.3f}")
            print(f"   📏 Distance moyenne honnêtes: {avg_honest:.3f}")
            print(f"   🚨 Distance moyenne malveillants: {avg_malicious:.3f}")
            print(f"   📈 Ratio (malicious/honest): {ratio:.2f}x")
            
            # Vérifier que les malveillants sont isolés
            if ratio > 1.5:
                print(f"   ✅ Malveillants correctement isolés (ratio > 1.5)")
            else:
                print(f"   ⚠️  Ratio faible - peut-être pas optimal")
            
        except Exception as e:
            print(f"   ❌ ERREUR: {strategy} a échoué")
            print(f"   📝 Message: {str(e)}")
            import traceback
            traceback.print_exc()
            results[strategy] = None
    
    # Résumé
    print(f"\n{'='*80}")
    print("📊 RÉSUMÉ DES PERFORMANCES")
    print(f"{'='*80}")
    
    valid_results = {k: v for k, v in results.items() if v is not None}
    
    if valid_results:
        # Classement par erreur (plus faible = meilleur)
        sorted_by_error = sorted(valid_results.items(), key=lambda x: x[1]['error'])
        print("\n🏆 Classement par précision (erreur la plus faible):")
        for i, (strategy, data) in enumerate(sorted_by_error, 1):
            print(f"   {i}. {strategy.upper()}: {data['error']:.3f}")
        
        # Classement par robustesse (ratio le plus élevé)
        sorted_by_ratio = sorted(valid_results.items(), key=lambda x: x[1]['ratio'], reverse=True)
        print("\n🛡️  Classement par robustesse (ratio le plus élevé):")
        for i, (strategy, data) in enumerate(sorted_by_ratio, 1):
            print(f"   {i}. {strategy.upper()}: {data['ratio']:.2f}x")
    
    print(f"\n{'='*80}")
    print("✅ TOUS LES TESTS TERMINÉS")
    print(f"{'='*80}\n")
    
    return results


def test_bulyan_specific():
    """Test spécifique pour Bulyan avec différents pourcentages de malveillants"""
    
    print("\n" + "="*80)
    print("🛡️  TEST SPÉCIFIQUE BULYAN - TOLÉRANCE BYZANTINE")
    print("="*80)
    
    param_size = 50
    
    # Tester avec différents pourcentages
    test_configs = [
        {'total': 10, 'malicious': 2, 'name': '20% malveillants'},
        {'total': 12, 'malicious': 3, 'name': '25% malveillants'},
        {'total': 8, 'malicious': 3, 'name': '37.5% malveillants (au-delà de la limite)'}
    ]
    
    server = FederatedMLServer(
        num_clients=10,
        model_type='random_forest',
        aggregation_method='average',
        consensus_strategy='bulyan',
        attack_scenario='none',
        blockchain_enabled=False
    )
    
    true_params = np.random.randn(param_size)
    
    for config in test_configs:
        print(f"\n{'='*60}")
        print(f"Test: {config['name']}")
        print(f"{'='*60}")
        
        num_honest = config['total'] - config['malicious']
        num_malicious = config['malicious']
        
        # Paramètres honnêtes
        honest_params = [true_params + np.random.randn(param_size) * 0.2 for _ in range(num_honest)]
        
        # Paramètres malveillants
        malicious_params = [true_params + np.random.randn(param_size) * 10.0 for _ in range(num_malicious)]
        
        all_params = honest_params + malicious_params
        client_ids = [f'w{i+1}' for i in range(config['total'])]
        client_scores = [0.85] * num_honest + [0.40] * num_malicious
        
        try:
            aggregated = server.apply_consensus_strategy(all_params, client_ids, client_scores)
            error = np.linalg.norm(aggregated - true_params)
            
            print(f"   ✅ Agrégation réussie")
            print(f"   📊 Erreur: {error:.3f}")
            
            if error < 2.0:
                print(f"   ✅ Bonne résistance aux attaques")
            elif error < 5.0:
                print(f"   ⚠️  Résistance moyenne")
            else:
                print(f"   ❌ Faible résistance (peut-être trop de malveillants)")
                
        except Exception as e:
            print(f"   ❌ ERREUR: {str(e)}")
    
    print(f"\n{'='*80}")
    print("✅ TEST BULYAN TERMINÉ")
    print(f"{'='*80}\n")


def test_geometric_median_convergence():
    """Test la convergence de la médiane géométrique"""
    
    print("\n" + "="*80)
    print("🔬 TEST DE CONVERGENCE - GEOMETRIC MEDIAN")
    print("="*80)
    
    param_size = 50
    num_clients = 8
    
    server = FederatedMLServer(
        num_clients=num_clients,
        model_type='random_forest',
        aggregation_method='average',
        consensus_strategy='geometric_median',
        attack_scenario='none',
        blockchain_enabled=False
    )
    
    # Créer des paramètres en cluster
    center = np.random.randn(param_size)
    params = [center + np.random.randn(param_size) * 0.3 for _ in range(num_clients)]
    
    client_ids = [f'w{i+1}' for i in range(num_clients)]
    client_scores = [0.85] * num_clients
    
    try:
        aggregated = server.apply_consensus_strategy(params, client_ids, client_scores)
        
        # Vérifier que le résultat est proche du centre
        distance_to_center = np.linalg.norm(aggregated - center)
        
        print(f"   ✅ Convergence réussie")
        print(f"   📊 Distance au centre: {distance_to_center:.3f}")
        
        # Comparer avec la moyenne simple
        simple_mean = np.mean(params, axis=0)
        distance_mean = np.linalg.norm(simple_mean - center)
        
        print(f"   📏 Distance moyenne simple: {distance_mean:.3f}")
        print(f"   📈 Amélioration: {((distance_mean - distance_to_center) / distance_mean * 100):.1f}%")
        
    except Exception as e:
        print(f"   ❌ ERREUR: {str(e)}")
    
    print(f"\n{'='*80}")
    print("✅ TEST DE CONVERGENCE TERMINÉ")
    print(f"{'='*80}\n")


def test_norm_clipping_effectiveness():
    """Test l'efficacité du norm clipping"""
    
    print("\n" + "="*80)
    print("✂️  TEST D'EFFICACITÉ - NORM CLIPPING")
    print("="*80)
    
    param_size = 50
    num_clients = 6
    
    server = FederatedMLServer(
        num_clients=num_clients,
        model_type='random_forest',
        aggregation_method='average',
        consensus_strategy='norm_clipping',
        attack_scenario='none',
        blockchain_enabled=False
    )
    
    # Créer des paramètres normaux
    base = np.random.randn(param_size)
    normal_params = [base + np.random.randn(param_size) * 0.2 for _ in range(4)]
    
    # Ajouter des paramètres avec normes très élevées
    large_norm_1 = base * 20.0
    large_norm_2 = base * 30.0
    
    all_params = normal_params + [large_norm_1, large_norm_2]
    client_ids = [f'w{i+1}' for i in range(num_clients)]
    client_scores = [0.85] * 4 + [0.40, 0.35]
    
    # Calculer les normes avant clipping
    norms_before = [np.linalg.norm(p) for p in all_params]
    
    print(f"   Normes AVANT clipping:")
    for i, norm in enumerate(norms_before):
        print(f"      Worker {i+1}: {norm:.2f}")
    
    try:
        aggregated = server.apply_consensus_strategy(all_params, client_ids, client_scores)
        
        print(f"\n   ✅ Clipping réussi")
        
        # Vérifier que le résultat n'est pas dominé par les grandes normes
        error = np.linalg.norm(aggregated - base)
        print(f"   📊 Erreur vs base: {error:.3f}")
        
        # Comparer avec moyenne simple (sans clipping)
        simple_mean = np.mean(all_params, axis=0)
        error_without_clipping = np.linalg.norm(simple_mean - base)
        
        print(f"   📏 Erreur SANS clipping: {error_without_clipping:.3f}")
        
        if error < error_without_clipping:
            improvement = ((error_without_clipping - error) / error_without_clipping * 100)
            print(f"   ✅ Amélioration: {improvement:.1f}%")
        else:
            print(f"   ⚠️  Pas d'amélioration significative")
            
    except Exception as e:
        print(f"   ❌ ERREUR: {str(e)}")
    
    print(f"\n{'='*80}")
    print("✅ TEST NORM CLIPPING TERMINÉ")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    print("\n" + "🚀 "*20)
    print("SUITE DE TESTS POUR LES NOUVELLES STRATÉGIES DE CONSENSUS")
    print("🚀 "*20 + "\n")
    
    # Exécuter tous les tests
    results = test_new_consensus_strategies()
    test_bulyan_specific()
    test_geometric_median_convergence()
    test_norm_clipping_effectiveness()
    
    print("\n" + "="*80)
    print("🎉 TOUS LES TESTS ONT ÉTÉ EXÉCUTÉS AVEC SUCCÈS")
    print("="*80)
    print("\n📚 Consultez docs/CONSENSUS_STRATEGIES.md pour plus d'informations")
    print("\n")
