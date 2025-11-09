"""
Script de test complet pour le backend
Vérifie l'homogénéité et la cohérence de tous les composants
"""

import sys
import subprocess
import time
from pathlib import Path

def print_header(text):
    """Affiche un en-tête formaté"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")

def run_test_suite(test_file, description):
    """Lance une suite de tests"""
    print(f"🧪 {description}...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", test_file, "-v", "--tb=short"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print(f"   ✅ SUCCÈS")
    else:
        print(f"   ❌ ÉCHEC")
        print(result.stdout)
        print(result.stderr)
    
    return result.returncode == 0

def main():
    """Exécute tous les tests"""
    print_header("🚀 TESTS COMPLETS - BLOCKCHAIN FEDERATED LEARNING")
    print("Auteur: ANOUAR EL IDRISSI (anouarelidrissi2004@gmail.com)")
    print("Date:", time.strftime("%d/%m/%Y %H:%M:%S"))
    
    # Vérifier que pytest est installé
    try:
        import pytest
    except ImportError:
        print("❌ pytest n'est pas installé. Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest", "pytest-cov"])
        import pytest
    
    results = {}
    
    # 1. Tests du backend
    print_header("1️⃣  TESTS DU BACKEND (app_v2.py)")
    results['backend'] = run_test_suite("tests/test_backend.py", "Backend API")
    
    # 2. Tests des modèles
    print_header("2️⃣  TESTS DES MODÈLES ML (8 modèles)")
    results['models'] = run_test_suite("tests/test_models.py", "Modèles ML")
    
    # 3. Tests des attaques
    print_header("3️⃣  TESTS DES ATTAQUES (7 types)")
    results['attacks'] = run_test_suite("tests/test_attacks.py", "Scénarios d'attaque")
    
    # 4. Tests d'intégration
    print_header("4️⃣  TESTS D'INTÉGRATION (end-to-end)")
    results['integration'] = run_test_suite("tests/test_integration.py", "Intégration")
    
    # 5. Test de tous les modèles
    print_header("5️⃣  VALIDATION DES 8 MODÈLES")
    print("🧪 Validation complète des modèles...")
    result = subprocess.run([sys.executable, "test_all_models.py"], capture_output=True, text=True)
    print(result.stdout)
    results['model_validation'] = result.returncode == 0
    
    # Résumé
    print_header("📊 RÉSUMÉ DES TESTS")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print(f"Tests réussis: {passed}/{total}\n")
    
    for test_name, passed in results.items():
        status = "✅" if passed else "❌"
        print(f"  {status} {test_name.upper()}")
    
    print("\n" + "=" * 80)
    
    if passed == total:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
        print("✅ Backend homogène et cohérent")
        print("✅ Tous les modèles fonctionnels")
        print("✅ Attaques correctement implémentées")
        print("✅ Intégration complète validée")
        return 0
    else:
        print(f"⚠️  {total - passed} test(s) ont échoué")
        print("Vérifiez les erreurs ci-dessus")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
