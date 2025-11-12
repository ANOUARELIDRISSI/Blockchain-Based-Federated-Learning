"""
Script pour vérifier la distribution des données entre les workers
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

# Charger les données
df = pd.read_csv('synthetic_or_data_classified.csv')
X = df.iloc[:, :-1].values
y = df.iloc[:, -1].values

print("="*80)
print("📊 ANALYSE DE LA DISTRIBUTION DES DONNÉES")
print("="*80)

print(f"\n✓ Total des données: {len(X):,} échantillons")
print(f"✓ Nombre de features: {X.shape[1]}")
print(f"✓ Taille du fichier: 2.85 MB")

# Test avec différentes configurations
configurations = [
    {'workers': 3, 'rounds': 5},
    {'workers': 5, 'rounds': 5},
    {'workers': 7, 'rounds': 10},
    {'workers': 10, 'rounds': 10}
]

for config in configurations:
    num_workers = config['workers']
    num_rounds = config['rounds']
    
    print(f"\n{'='*80}")
    print(f"Configuration: {num_workers} workers, {num_rounds} rounds")
    print(f"{'='*80}")
    
    # Séparation train/test (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"\n📦 Après séparation train/test:")
    print(f"   • Train: {len(X_train):,} échantillons (80%)")
    print(f"   • Test:  {len(X_test):,} échantillons (20%)")
    
    # Distribution IID entre workers
    indices = np.random.permutation(len(X_train))
    split_indices = np.array_split(indices, num_workers)
    
    print(f"\n👥 Distribution entre {num_workers} workers:")
    total_samples = 0
    min_samples = float('inf')
    max_samples = 0
    
    for i, client_indices in enumerate(split_indices):
        num_samples = len(client_indices)
        total_samples += num_samples
        min_samples = min(min_samples, num_samples)
        max_samples = max(max_samples, num_samples)
        
        # Estimer le temps d'entraînement par worker
        # Random Forest avec 50 trees sur ~10k samples = ~1-2 secondes
        estimated_time_per_round = (num_samples / 10000) * 1.5  # secondes
        total_training_time = estimated_time_per_round * num_rounds
        
        print(f"   Worker {i+1}: {num_samples:,} échantillons")
        print(f"      → ~{estimated_time_per_round:.2f}s par round")
        print(f"      → ~{total_training_time:.2f}s total pour {num_rounds} rounds")
    
    avg_samples = total_samples / num_workers
    print(f"\n📊 Statistiques:")
    print(f"   • Moyenne par worker: {avg_samples:,.0f} échantillons")
    print(f"   • Min: {min_samples:,} échantillons")
    print(f"   • Max: {max_samples:,} échantillons")
    print(f"   • Équilibre: {(min_samples/max_samples)*100:.1f}%")
    
    # Estimation du temps total
    estimated_total_time = (avg_samples / 10000) * 1.5 * num_rounds
    print(f"\n⏱️  Temps estimé total d'entraînement:")
    print(f"   • Par round: ~{(avg_samples / 10000) * 1.5:.2f} secondes")
    print(f"   • Total ({num_rounds} rounds): ~{estimated_total_time:.2f} secondes ({estimated_total_time/60:.1f} minutes)")
    
    # Avec différents modèles
    print(f"\n🤖 Temps estimé selon le modèle:")
    models = {
        'random_forest': 1.5,
        'gradient_boosting': 3.0,
        'svm': 5.0,
        'stacking': 8.0
    }
    
    for model_name, multiplier in models.items():
        time_per_round = (avg_samples / 10000) * multiplier
        total_time = time_per_round * num_rounds
        print(f"   • {model_name:20s}: ~{time_per_round:.2f}s/round → {total_time:.2f}s total ({total_time/60:.1f}min)")

print(f"\n{'='*80}")
print("✅ ANALYSE TERMINÉE")
print("="*80)
print("\n💡 Observations:")
print("   • Avec 60,000 lignes, chaque worker a suffisamment de données")
print("   • L'entraînement devrait prendre quelques secondes par round")
print("   • Si c'est TRÈS rapide (< 0.5s), vérifiez les paramètres du modèle")
print("   • Random Forest par défaut: 50 arbres (rapide)")
print("   • Pour ralentir: utilisez Gradient Boosting ou SVM")
