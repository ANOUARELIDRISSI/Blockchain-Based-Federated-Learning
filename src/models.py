"""
Modèles de classification ML et CNN pour la qualité de l'air
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Import TensorFlow avec gestion d'erreur
try:
    import os
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Réduire les logs TensorFlow
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    TF_AVAILABLE = True
except Exception as e:
    print(f"⚠️  Warning: TensorFlow import failed: {e}")
    print("   CNN model will not be available.")
    TF_AVAILABLE = False
    tf = None
    keras = None
    layers = None


class MLModels:
    """Modèles ML traditionnels pour la classification"""
    
    def __init__(self):
        self.models = {
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'SVM': SVC(kernel='rbf', random_state=42),
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42)
        }
        self.scaler = StandardScaler()
        self.trained_models = {}
    
    def train(self, X_train, y_train):
        """Entraîne tous les modèles ML"""
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        for name, model in self.models.items():
            print(f"\n🔧 Entraînement: {name}")
            model.fit(X_train_scaled, y_train)
            self.trained_models[name] = model
            print(f"✓ {name} entraîné avec succès")
    
    def evaluate(self, X_test, y_test):
        """Évalue tous les modèles ML"""
        X_test_scaled = self.scaler.transform(X_test)
        results = {}
        
        for name, model in self.trained_models.items():
            y_pred = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            results[name] = {
                'accuracy': accuracy,
                'predictions': y_pred,
                'report': classification_report(y_test, y_pred)
            }
            print(f"\n📊 {name} - Précision: {accuracy:.4f}")
            print(results[name]['report'])
        
        return results
    
    def predict(self, X, model_name='Random Forest'):
        """Prédiction avec un modèle spécifique"""
        X_scaled = self.scaler.transform(X)
        return self.trained_models[model_name].predict(X_scaled)


class CNNModel:
    """Modèle CNN pour la classification des données de capteurs"""
    
    def __init__(self, input_shape, num_classes):
        if not TF_AVAILABLE:
            raise RuntimeError("TensorFlow is not available. Cannot create CNN model.")
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.model = None
        self.scaler = StandardScaler()
        self.history = None
    
    def build_model(self):
        """Construit l'architecture CNN 1D pour les données de capteurs"""
        model = keras.Sequential([
            # Reshape pour CNN 1D
            layers.Reshape((self.input_shape, 1), input_shape=(self.input_shape,)),
            
            # Premier bloc convolutionnel
            layers.Conv1D(64, kernel_size=3, activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling1D(pool_size=2),
            layers.Dropout(0.3),
            
            # Deuxième bloc convolutionnel
            layers.Conv1D(128, kernel_size=3, activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling1D(pool_size=2),
            layers.Dropout(0.3),
            
            # Troisième bloc convolutionnel
            layers.Conv1D(256, kernel_size=3, activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.GlobalAveragePooling1D(),
            layers.Dropout(0.4),
            
            # Couches denses
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.3),
            
            # Couche de sortie
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def train(self, X_train, y_train, X_val=None, y_val=None, epochs=50, batch_size=32):
        """Entraîne le modèle CNN"""
        if self.model is None:
            self.build_model()
        
        # Normalisation des données
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=10,
                restore_best_weights=True
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss' if X_val is not None else 'loss',
                factor=0.5,
                patience=5,
                min_lr=1e-6
            )
        ]
        
        validation_data = None
        if X_val is not None and y_val is not None:
            X_val_scaled = self.scaler.transform(X_val)
            validation_data = (X_val_scaled, y_val)
        
        print("\n🔧 Entraînement du modèle CNN...")
        self.history = self.model.fit(
            X_train_scaled, y_train,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        print("✓ CNN entraîné avec succès")
        
        return self.history
    
    def evaluate(self, X_test, y_test):
        """Évalue le modèle CNN"""
        X_test_scaled = self.scaler.transform(X_test)
        loss, accuracy = self.model.evaluate(X_test_scaled, y_test, verbose=0)
        
        y_pred_proba = self.model.predict(X_test_scaled)
        y_pred = np.argmax(y_pred_proba, axis=1)
        
        print(f"\n📊 CNN - Précision: {accuracy:.4f}")
        print("\nRapport de classification:")
        print(classification_report(y_test, y_pred, 
                                     target_names=['Critique', 'Normal', 'Warning']))
        
        return {
            'loss': loss,
            'accuracy': accuracy,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
    
    def predict(self, X):
        """Prédiction avec le modèle CNN"""
        X_scaled = self.scaler.transform(X)
        y_pred_proba = self.model.predict(X_scaled)
        return np.argmax(y_pred_proba, axis=1)
    
    def get_weights(self):
        """Retourne les poids du modèle pour l'apprentissage fédéré"""
        return self.model.get_weights()
    
    def set_weights(self, weights):
        """Définit les poids du modèle pour l'apprentissage fédéré"""
        self.model.set_weights(weights)
    
    def save_model(self, filepath):
        """Sauvegarde le modèle"""
        self.model.save(filepath)
        print(f"✓ Modèle sauvegardé: {filepath}")
    
    def load_model(self, filepath):
        """Charge le modèle"""
        self.model = keras.models.load_model(filepath)
        print(f"✓ Modèle chargé: {filepath}")
