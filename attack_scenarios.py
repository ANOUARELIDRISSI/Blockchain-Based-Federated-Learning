"""
Scénarios d'attaque pour tester la sécurité de la blockchain
et le système de consensus dans l'apprentissage fédéré
"""
import numpy as np
import random


class AttackScenario:
    """Classe de base pour les scénarios d'attaque"""
    
    def __init__(self, name, description, severity):
        self.name = name
        self.description = description
        self.severity = severity  # low, medium, high, critical
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Applique l'attaque - à surcharger par les sous-classes"""
        raise NotImplementedError


class PoisonedDataAttack(AttackScenario):
    """Attaque par empoisonnement des données d'entraînement"""
    
    def __init__(self, poison_ratio=0.3):
        super().__init__(
            name="Poisoned Data Attack",
            description=f"Corrompt {poison_ratio*100}% des labels d'entraînement",
            severity="high"
        )
        self.poison_ratio = poison_ratio
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Inverse aléatoirement des labels"""
        print(f"   ⚠️  ATTAQUE: Client {client_id} - Empoisonnement des données ({self.poison_ratio*100}%)")
        
        # Copier les données
        y_corrupted = y_data.copy()
        
        # Sélectionner aléatoirement des échantillons à corrompre
        num_to_poison = int(len(y_data) * self.poison_ratio)
        poison_indices = np.random.choice(len(y_data), size=num_to_poison, replace=False)
        
        # Changer les labels pour des valeurs incorrectes
        unique_labels = np.unique(y_data)
        for idx in poison_indices:
            # Choisir un label différent de l'original
            original_label = y_corrupted[idx]
            other_labels = [l for l in unique_labels if l != original_label]
            y_corrupted[idx] = np.random.choice(other_labels)
        
        return X_data, y_corrupted


class ModelPoisonAttack(AttackScenario):
    """Attaque par modification malveillante des paramètres du modèle"""
    
    def __init__(self, noise_scale=10.0):
        super().__init__(
            name="Model Poison Attack",
            description=f"Ajoute du bruit aux paramètres du modèle (échelle: {noise_scale})",
            severity="critical"
        )
        self.noise_scale = noise_scale
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Ajoute du bruit aux paramètres après l'entraînement"""
        print(f"   ⚠️  ATTAQUE: Client {client_id} - Empoisonnement du modèle (bruit x{self.noise_scale})")
        
        # Cette attaque sera appliquée après l'entraînement
        # Elle modifie directement les paramètres du modèle
        return X_data, y_data, {'poison_model': True, 'noise_scale': self.noise_scale}


class LazyWorkerAttack(AttackScenario):
    """Attaque par worker paresseux qui retourne des prédictions aléatoires"""
    
    def __init__(self):
        super().__init__(
            name="Lazy Worker Attack",
            description="Retourne des prédictions aléatoires sans entraînement",
            severity="medium"
        )
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Simule un worker qui ne s'entraîne pas correctement"""
        print(f"   ⚠️  ATTAQUE: Client {client_id} - Worker paresseux (prédictions aléatoires)")
        
        # Utiliser très peu de données pour l'entraînement
        sample_size = min(50, len(X_data) // 10)
        indices = np.random.choice(len(X_data), size=sample_size, replace=False)
        
        return X_data[indices], y_data[indices]


class GradientInversionAttack(AttackScenario):
    """Attaque par inversion des gradients (pour extraire les données)"""
    
    def __init__(self):
        super().__init__(
            name="Gradient Inversion Attack",
            description="Tente d'inverser les gradients pour extraire des données privées",
            severity="high"
        )
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Simule une tentative d'extraction de données"""
        print(f"   ⚠️  ATTAQUE: Client {client_id} - Tentative d'inversion de gradient")
        
        # Pour cette simulation, on va juste marquer le client
        # Dans un vrai système, cela nécessiterait une détection plus sophistiquée
        return X_data, y_data, {'gradient_inversion': True}


class BypassAttack(AttackScenario):
    """Attaque par contournement du système de consensus"""
    
    def __init__(self):
        super().__init__(
            name="Consensus Bypass Attack",
            description="Tente de contourner le mécanisme de consensus",
            severity="critical"
        )
    
    def apply_attack(self, model, X_data, y_data, client_id):
        """Tente de manipuler les métriques pour paraître légitime"""
        print(f"   ⚠️  ATTAQUE: Client {client_id} - Tentative de contournement du consensus")
        
        # Entraîner sur un sous-ensemble biaisé pour obtenir de bonnes métriques locales
        # mais avec des données empoisonnées
        poison_ratio = 0.2
        num_to_poison = int(len(y_data) * poison_ratio)
        poison_indices = np.random.choice(len(y_data), size=num_to_poison, replace=False)
        
        y_corrupted = y_data.copy()
        unique_labels = np.unique(y_data)
        for idx in poison_indices:
            original_label = y_corrupted[idx]
            other_labels = [l for l in unique_labels if l != original_label]
            y_corrupted[idx] = np.random.choice(other_labels)
        
        return X_data, y_corrupted, {'bypass_attempt': True}


class AttackManager:
    """Gestionnaire des scénarios d'attaque"""
    
    def __init__(self):
        self.scenarios = {
            'none': None,
            'poisoned_data': PoisonedDataAttack(poison_ratio=0.3),
            'poisoned_data_light': PoisonedDataAttack(poison_ratio=0.1),
            'poisoned_data_heavy': PoisonedDataAttack(poison_ratio=0.5),
            'model_poison': ModelPoisonAttack(noise_scale=10.0),
            'lazy_worker': LazyWorkerAttack(),
            'gradient_inversion': GradientInversionAttack(),
            'bypass_consensus': BypassAttack(),
            'mixed_attack': 'multiple'  # Plusieurs attaques combinées
        }
        
        self.attack_history = []
    
    def get_available_attacks(self):
        """Retourne la liste des attaques disponibles"""
        return {
            name: {
                'description': scenario.description if scenario else 'No attack',
                'severity': scenario.severity if scenario else 'none'
            }
            for name, scenario in self.scenarios.items()
            if name != 'mixed_attack'
        }
    
    def apply_attack_to_client(self, attack_name, client_id, model, X_data, y_data):
        """Applique une attaque à un client spécifique"""
        if attack_name == 'none' or attack_name not in self.scenarios:
            return X_data, y_data, {}
        
        scenario = self.scenarios[attack_name]
        if scenario is None:
            return X_data, y_data, {}
        
        # Enregistrer l'attaque
        self.attack_history.append({
            'client_id': client_id,
            'attack': attack_name,
            'severity': scenario.severity
        })
        
        result = scenario.apply_attack(model, X_data, y_data, client_id)
        
        # Gérer les différents types de retour
        if len(result) == 2:
            return result[0], result[1], {}
        elif len(result) == 3:
            return result[0], result[1], result[2]
        else:
            return X_data, y_data, {}
    
    def poison_model_parameters(self, model, client_id, attack_metadata):
        """Applique un empoisonnement aux paramètres du modèle après l'entraînement"""
        if not attack_metadata.get('poison_model', False):
            return model
        
        noise_scale = attack_metadata.get('noise_scale', 1.0)
        
        # Ajouter du bruit aux paramètres selon le type de modèle
        model_type = type(model).__name__
        
        if model_type == 'RandomForestClassifier':
            # Pour Random Forest, on ne peut pas vraiment modifier les arbres
            # On va marquer le modèle comme corrompu
            pass
        elif model_type == 'SVC':
            # Pour SVM, modifier les support vectors si possible
            if hasattr(model, 'support_vectors_') and model.support_vectors_ is not None:
                noise = np.random.normal(0, noise_scale, model.support_vectors_.shape)
                model.support_vectors_ = model.support_vectors_ + noise
        elif model_type == 'LogisticRegression':
            # Pour LR, modifier les coefficients
            if hasattr(model, 'coef_') and model.coef_ is not None:
                noise = np.random.normal(0, noise_scale, model.coef_.shape)
                model.coef_ = model.coef_ + noise
        
        return model
    
    def get_attack_report(self):
        """Génère un rapport des attaques détectées"""
        if not self.attack_history:
            return "Aucune attaque détectée"
        
        report = "\n" + "="*80 + "\n"
        report += "🛡️  RAPPORT DE SÉCURITÉ - ATTAQUES DÉTECTÉES\n"
        report += "="*80 + "\n"
        
        attack_counts = {}
        for attack in self.attack_history:
            attack_name = attack['attack']
            if attack_name not in attack_counts:
                attack_counts[attack_name] = {'count': 0, 'clients': [], 'severity': attack['severity']}
            attack_counts[attack_name]['count'] += 1
            attack_counts[attack_name]['clients'].append(attack['client_id'])
        
        for attack_name, info in attack_counts.items():
            severity_emoji = {
                'low': '🟢',
                'medium': '🟡',
                'high': '🟠',
                'critical': '🔴'
            }.get(info['severity'], '⚪')
            
            report += f"\n{severity_emoji} {attack_name.upper()}\n"
            report += f"   Sévérité: {info['severity'].upper()}\n"
            report += f"   Occurrences: {info['count']}\n"
            report += f"   Clients malveillants: {info['clients']}\n"
        
        report += "\n" + "="*80 + "\n"
        
        return report


def create_attack_configuration(num_clients, attack_scenario='none'):
    """
    Crée une configuration d'attaque pour les clients
    
    Args:
        num_clients: Nombre total de clients
        attack_scenario: Scénario d'attaque ('none', 'single_attacker', 'multiple_attackers', 
                        'coordinated_attack', 'random_attacks')
    
    Returns:
        Dict mapping client_id -> attack_type
    """
    config = {i+1: 'none' for i in range(num_clients)}
    
    if attack_scenario == 'none':
        return config
    
    elif attack_scenario == 'single_attacker':
        # Un seul attaquant aléatoire
        attacker = random.randint(1, num_clients)
        config[attacker] = random.choice(['poisoned_data', 'model_poison', 'lazy_worker'])
    
    elif attack_scenario == 'multiple_attackers':
        # 30% des clients sont des attaquants avec différents types d'attaques
        num_attackers = max(1, int(num_clients * 0.3))
        attackers = random.sample(range(1, num_clients + 1), num_attackers)
        
        # Diversifier les attaques pour voir différentes pénalités
        attacks = [
            'poisoned_data_light',    # -15 pts (léger)
            'poisoned_data',          # -20 pts (moyen)
            'lazy_worker',            # -25 pts (moyen-élevé)
            'poisoned_data_heavy',    # -30 pts (élevé)
            'model_poison',           # -35 pts (critique)
            'gradient_inversion',     # -40 pts (très critique)
            'bypass_consensus'        # -45 pts (maximal)
        ]
        
        # Assigner différentes attaques pour observer la variété
        for i, attacker in enumerate(attackers):
            config[attacker] = attacks[i % len(attacks)]
    
    elif attack_scenario == 'coordinated_attack':
        # 50% des clients font la même attaque (coordonnée)
        num_attackers = max(1, int(num_clients * 0.5))
        attackers = random.sample(range(1, num_clients + 1), num_attackers)
        coordinated_attack = random.choice(['poisoned_data', 'model_poison'])
        for attacker in attackers:
            config[attacker] = coordinated_attack
    
    elif attack_scenario == 'random_attacks':
        # Attaques aléatoires sur 40% des clients
        num_attackers = max(1, int(num_clients * 0.4))
        attackers = random.sample(range(1, num_clients + 1), num_attackers)
        attacks = ['poisoned_data_light', 'poisoned_data', 'poisoned_data_heavy', 
                  'model_poison', 'lazy_worker', 'gradient_inversion', 'bypass_consensus']
        for attacker in attackers:
            config[attacker] = random.choice(attacks)
    
    elif attack_scenario == 'diverse_attacks':
        # Scénario optimal pour observer toutes les pénalités différentes
        # Chaque type d'attaque est assigné à un worker différent
        attacks_progression = [
            'poisoned_data_light',    # Worker 1: -15 pts/round → bloqué round 7
            'poisoned_data',          # Worker 2: -20 pts/round → bloqué round 5
            'lazy_worker',            # Worker 3: -25 pts/round → bloqué round 4
            'poisoned_data_heavy',    # Worker 4: -30 pts/round → bloqué round 3-4
            'model_poison',           # Worker 5: -35 pts/round → bloqué round 3
            'gradient_inversion',     # Worker 6: -40 pts/round → bloqué round 2-3
            'bypass_consensus'        # Worker 7: -45 pts/round → bloqué round 2
        ]
        
        # Assigner les attaques aux premiers workers
        for i in range(min(len(attacks_progression), num_clients)):
            config[i + 1] = attacks_progression[i]
    
    return config
