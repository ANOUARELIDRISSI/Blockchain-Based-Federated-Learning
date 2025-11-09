#!/usr/bin/env python
"""
Script pour vérifier l'homogénéité du backend
Lance uniquement les tests essentiels d'homogénéité
"""

import subprocess
import sys

def main():
    print("=" * 80)
    print("🔍 VÉRIFICATION HOMOGÉNÉITÉ BACKEND - app_v2.py")
    print("=" * 80)
    print()
    
    print("📋 Tests exécutés:")
    print("   ✅ Format JSON uniforme sur tous les endpoints")
    print("   ✅ CORS activé pour compatibilité frontend")
    print("   ✅ Structure de données cohérente")
    print("   ✅ Support des 8 modèles ML")
    print()
    
    # Lancer les tests
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_quick_homogeneity.py", "-v"],
        capture_output=False
    )
    
    print()
    print("=" * 80)
    
    if result.returncode == 0:
        print("✅ BACKEND HOMOGÈNE ET COHÉRENT !")
        print()
        print("Le backend app_v2.py est validé pour:")
        print("   - Réponses JSON uniformes")
        print("   - CORS configuré correctement")
        print("   - Structures de données cohérentes")
        print("   - 8 modèles ML supportés")
        return 0
    else:
        print("❌ PROBLÈME D'HOMOGÉNÉITÉ DÉTECTÉ")
        print()
        print("Vérifiez les erreurs ci-dessus")
        return 1

if __name__ == "__main__":
    sys.exit(main())
