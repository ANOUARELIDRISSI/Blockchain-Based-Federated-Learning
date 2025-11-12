"""
Test de compatibilité de tous les modèles avec le backend
Ce script vérifie que les 8 modèles (3 base + 5 ensemble) peuvent être instanciés
"""

import sys
import numpy as np

MODELS_TO_TEST = [
    # Modèles de base
    ('random_forest', '🌲 Random Forest'),
    ('svm', '🎯 Support Vector Machine'),
    ('logistic_regression', '📊 Régression Logistique'),
    
    # Modèles d'ensemble
    ('gradient_boosting', '🚀 Gradient Boosting'),
    ('adaboost', '⚡ AdaBoost'),
    ('bagging', '🎒 Bagging'),
    ('voting', '🗳️  Voting Classifier'),
    ('stacking', '📚 Stacking Classifier'),
]

def test_model_creation(model_type, display_name):
    """Teste si un modèle peut être créé sans erreur"""
    try:
        # Importation locale pour éviter les problèmes
        from federated_learning_ml import FederatedMLClient
        
        # Données factices pour le test
        X_dummy = np.random.rand(10, 8)  # 10 échantillons, 8 features
        y_dummy = np.random.randint(0, 3, 10)  # 10 labels (3 classes)
        
        # Test de création du client qui instancie le modèle
        client = FederatedMLClient(
            client_id=1,
            X_data=X_dummy,
            y_data=y_dummy,
            model_type=model_type
        )
        # Le modèle est créé dans __init__, si pas d'erreur c'est OK
        print(f"  ✅ {display_name:30s} → Compatible")
        return True
    except Exception as e:
        print(f"  ❌ {display_name:30s} → Erreur: {str(e)[:50]}")
        return False

if __name__ == "__main__":
    print("=" * 80)
    print("🔍 TEST DE COMPATIBILITÉ DES MODÈLES AVEC LE BACKEND")
    print("=" * 80)
    print("\n📋 Test de création de FederatedLearning pour chaque modèle...\n")
    
    results = []
    for model_type, display_name in MODELS_TO_TEST:
        success = test_model_creation(model_type, display_name)
        results.append((model_type, success))
    
    # Résumé
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\n✅ Modèles compatibles : {passed}/{total}")
    
    if passed == total:
        print("\n🎉 SUCCÈS ! Tous les modèles sont compatibles avec le backend !")
        sys.exit(0)
    else:
        failed = [model for model, success in results if not success]
        print(f"\n⚠️  Modèles incompatibles : {', '.join(failed)}")
        sys.exit(1)
