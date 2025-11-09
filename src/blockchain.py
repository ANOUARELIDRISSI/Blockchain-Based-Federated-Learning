"""
Blockchain pour sécuriser l'apprentissage fédéré
"""
import hashlib
import json
import time
from datetime import datetime


class Block:
    """Bloc individuel de la blockchain"""
    
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        """Calcule le hash SHA-256 du bloc"""
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty=2):
        """
        Mine le bloc avec proof-of-work
        difficulty: nombre de zéros requis au début du hash
        """
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        print(f"   ⛏️  Bloc miné! Hash: {self.hash[:16]}... (nonce: {self.nonce})")
    
    def to_dict(self):
        """Convertit le bloc en dictionnaire"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }


class Blockchain:
    """Blockchain pour tracer les mises à jour du modèle fédéré"""
    
    def __init__(self, difficulty=2):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        """Crée le bloc genesis (premier bloc)"""
        genesis_data = {
            'description': 'Genesis Block - Federated Learning Blockchain',
            'created_at': datetime.now().isoformat()
        }
        genesis_block = Block(0, time.time(), genesis_data, "0")
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
    
    def get_latest_block(self):
        """Retourne le dernier bloc de la chaîne"""
        return self.chain[-1]
    
    def add_block(self, data):
        """
        Ajoute un nouveau bloc à la blockchain
        
        Args:
            data: Dictionnaire contenant les informations du round FL
                  (round number, model hash, participants, etc.)
        """
        previous_block = self.get_latest_block()
        new_index = previous_block.index + 1
        new_timestamp = time.time()
        
        # Ajouter un timestamp lisible
        data['timestamp'] = datetime.now().isoformat()
        
        new_block = Block(new_index, new_timestamp, data, previous_block.hash)
        new_block.mine_block(self.difficulty)
        
        self.chain.append(new_block)
        return new_block
    
    def is_chain_valid(self):
        """Vérifie l'intégrité de la blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Vérifier le hash du bloc actuel
            if current_block.hash != current_block.calculate_hash():
                print(f"❌ Hash invalide au bloc {i}")
                return False
            
            # Vérifier le lien avec le bloc précédent
            if current_block.previous_hash != previous_block.hash:
                print(f"❌ Chaîne brisée au bloc {i}")
                return False
        
        return True
    
    def get_block_by_round(self, round_num):
        """Récupère un bloc par numéro de round"""
        for block in self.chain:
            if isinstance(block.data, dict) and block.data.get('round') == round_num:
                return block
        return None
    
    def hash_model_weights(self, weights):
        """
        Crée un hash des poids du modèle
        
        Args:
            weights: Liste des poids du modèle (arrays numpy)
        """
        import numpy as np
        
        # Concaténer tous les poids en un seul array
        weights_flat = np.concatenate([w.flatten() for w in weights])
        
        # Créer un hash SHA-256
        weights_bytes = weights_flat.tobytes()
        return hashlib.sha256(weights_bytes).hexdigest()
    
    def save_chain(self, filepath):
        """Sauvegarde la blockchain dans un fichier JSON"""
        chain_data = [block.to_dict() for block in self.chain]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                'blockchain': chain_data,
                'difficulty': self.difficulty,
                'length': len(self.chain),
                'is_valid': self.is_chain_valid()
            }, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Blockchain sauvegardée: {filepath}")
    
    def load_chain(self, filepath):
        """Charge la blockchain depuis un fichier JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.chain = []
        for block_data in data['blockchain']:
            block = Block(
                block_data['index'],
                block_data['timestamp'],
                block_data['data'],
                block_data['previous_hash']
            )
            block.nonce = block_data['nonce']
            block.hash = block_data['hash']
            self.chain.append(block)
        
        self.difficulty = data['difficulty']
        print(f"✓ Blockchain chargée: {filepath}")
        print(f"   Blocs: {len(self.chain)}, Validité: {self.is_chain_valid()}")
    
    def print_chain(self):
        """Affiche la blockchain de manière lisible"""
        print("\n" + "="*80)
        print("📜 BLOCKCHAIN - HISTORIQUE DE L'APPRENTISSAGE FÉDÉRÉ")
        print("="*80)
        
        for i, block in enumerate(self.chain):
            print(f"\n{'─'*80}")
            print(f"Bloc #{block.index}")
            print(f"{'─'*80}")
            print(f"Timestamp: {datetime.fromtimestamp(block.timestamp).strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Hash: {block.hash}")
            print(f"Previous Hash: {block.previous_hash}")
            print(f"Nonce: {block.nonce}")
            print(f"\nDonnées:")
            for key, value in block.data.items():
                print(f"  {key}: {value}")
        
        print(f"\n{'='*80}")
        print(f"Chaîne valide: {'✓ Oui' if self.is_chain_valid() else '✗ Non'}")
        print(f"Nombre total de blocs: {len(self.chain)}")
        print("="*80)
    
    def get_statistics(self):
        """Retourne des statistiques sur la blockchain"""
        if len(self.chain) <= 1:
            return {
                'total_blocks': len(self.chain),
                'total_rounds': 0,
                'is_valid': self.is_chain_valid()
            }
        
        rounds = [block.data.get('round', 0) for block in self.chain[1:]]
        
        return {
            'total_blocks': len(self.chain),
            'total_rounds': len(rounds),
            'is_valid': self.is_chain_valid(),
            'difficulty': self.difficulty,
            'first_round_time': datetime.fromtimestamp(self.chain[1].timestamp).isoformat() if len(self.chain) > 1 else None,
            'last_round_time': datetime.fromtimestamp(self.chain[-1].timestamp).isoformat() if len(self.chain) > 1 else None
        }


def demo_blockchain():
    """Démonstration de la blockchain"""
    print("="*80)
    print("🔗 DÉMONSTRATION DE LA BLOCKCHAIN")
    print("="*80)
    
    # Créer une blockchain
    blockchain = Blockchain(difficulty=2)
    
    # Ajouter quelques blocs
    print("\n📝 Ajout de blocs...")
    
    blockchain.add_block({
        'round': 1,
        'num_clients': 5,
        'model_hash': 'abc123...',
        'aggregation_method': 'FedAvg',
        'accuracy': 0.85
    })
    
    blockchain.add_block({
        'round': 2,
        'num_clients': 5,
        'model_hash': 'def456...',
        'aggregation_method': 'FedAvg',
        'accuracy': 0.87
    })
    
    blockchain.add_block({
        'round': 3,
        'num_clients': 5,
        'model_hash': 'ghi789...',
        'aggregation_method': 'FedAvg',
        'accuracy': 0.89
    })
    
    # Afficher la blockchain
    blockchain.print_chain()
    
    # Statistiques
    stats = blockchain.get_statistics()
    print("\n📊 Statistiques:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Sauvegarder
    blockchain.save_chain('demo_blockchain.json')
    
    # Test de validation
    print("\n🔍 Test de validation...")
    print(f"Blockchain valide: {'✓ Oui' if blockchain.is_chain_valid() else '✗ Non'}")
    
    # Simulation d'altération
    print("\n⚠️  Simulation d'altération du bloc 2...")
    blockchain.chain[2].data['accuracy'] = 0.99  # Modifier les données
    print(f"Blockchain valide après altération: {'✓ Oui' if blockchain.is_chain_valid() else '✗ Non'}")


if __name__ == "__main__":
    demo_blockchain()
