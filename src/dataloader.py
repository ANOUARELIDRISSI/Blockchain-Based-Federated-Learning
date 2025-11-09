"""
Chargeur de données pour le dataset de qualité de l'air
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler


class AirQualityDataLoader:
    """Charge et préprocesse les données de qualité de l'air"""
    
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.label_encoder = LabelEncoder()
        self.scaler = StandardScaler()
    
    def load_data(self):
        """
        Charge les données depuis le CSV et les préprocesse
        
        Returns:
            X: Features (numpy array)
            y: Labels encodés (numpy array)
            feature_names: Noms des features (list)
            class_names: Noms des classes (list)
        """
        # Charger le CSV
        df = pd.read_csv(self.csv_path)
        
        # Séparer features et target
        X = df.iloc[:, :-1].values  # Toutes les colonnes sauf la dernière
        y_raw = df.iloc[:, -1].values  # Dernière colonne (Classe)
        
        # Encoder les labels
        y = self.label_encoder.fit_transform(y_raw)
        
        # Noms des features et classes
        feature_names = df.columns[:-1].tolist()
        class_names = self.label_encoder.classes_.tolist()
        
        print(f"✓ Dataset chargé:")
        print(f"  - {X.shape[0]} échantillons")
        print(f"  - {X.shape[1]} features: {feature_names}")
        print(f"  - {len(class_names)} classes: {class_names}")
        
        return X, y, feature_names, class_names
    
    def get_label_encoder(self):
        """Retourne le label encoder"""
        return self.label_encoder
