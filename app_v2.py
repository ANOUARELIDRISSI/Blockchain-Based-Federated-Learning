"""
Dashboard complet pour l'apprentissage fédéré avec blockchain
Version 2 avec toutes les fonctionnalités avancées
"""
import os
import json
import threading
import time
import pickle
import numpy as np
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Chemins
OUTPUT_DIR = 'outputs/federated'
PROGRESS_FILE = os.path.join(OUTPUT_DIR, 'fl_progress.json')
REALTIME_FILE = os.path.join(OUTPUT_DIR, 'realtime_progress.json')
BLOCKCHAIN_FILE = os.path.join(OUTPUT_DIR, 'blockchain.json')
MODEL_FILE = os.path.join(OUTPUT_DIR, 'global_model.pkl')

os.makedirs(OUTPUT_DIR, exist_ok=True)

# État global
training_state = {
    'is_running': False,
    'current_round': 0,
    'total_rounds': 0,
    'status': 'idle',
    'error': None,
    'model_type': 'random_forest',
    'aggregation_method': 'average'
}

# État de sécurité
security_state = {
    'attack_scenario': 'none',
    'malicious_workers': [],
    'penalties': {},
    'blocked_workers': [],
    'suspicious_workers': [],
    'detection_history': []
}

def run_federated_learning(config):
    """Exécute l'apprentissage fédéré"""
    global training_state
    
    try:
        print(f"\n{'='*80}", flush=True)
        print(f"[APP] Starting federated learning with config: {config}", flush=True)
        print(f"{'='*80}\n", flush=True)
        
        training_state['is_running'] = True
        training_state['status'] = 'running'
        training_state['total_rounds'] = config['num_rounds']
        training_state['model_type'] = config['model_type']
        training_state['aggregation_method'] = config['aggregation_method']
        training_state['error'] = None
        
        from federated_learning_ml import main_with_config
        import sys
        
        def callback(round_num, data):
            print(f"\n[CALLBACK] Received data for round {round_num}", flush=True)
            training_state['current_round'] = round_num
            data['timestamp'] = datetime.now().isoformat()
            with open(REALTIME_FILE, 'w') as f:
                json.dump(data, f, indent=2)
                f.flush()  # Force write to disk
            print(f"[CALLBACK] Round {round_num} data saved to {REALTIME_FILE}", flush=True)
            sys.stdout.flush()  # Force console output
        
        # Configuration complète
        fl_config = {
            'num_clients': config['num_workers'],
            'num_rounds': config['num_rounds'],
            'model_type': config['model_type'],
            'aggregation_method': config['aggregation_method'],
            'consensus_strategy': config.get('consensus_strategy', 'majority'),
            'attack_scenario': config.get('attack_scenario', 'none'),
            'redistribution_strategy': config.get('redistribution_strategy', 'all'),
            'rotation_strategy': config.get('rotation_strategy', 'none'),
            'data_path': 'synthetic_or_data_classified.csv',
            'output_dir': OUTPUT_DIR,
            'realtime_file': REALTIME_FILE
        }
        
        # Exécution
        print(f"[APP] Calling main_with_config...", flush=True)
        main_with_config(fl_config, callback=callback)
        
        print(f"[APP] Training completed successfully!", flush=True)
        training_state['status'] = 'completed'
        training_state['is_running'] = False
        
    except Exception as e:
        import traceback
        error_msg = f"Error during training: {str(e)}\n{traceback.format_exc()}"
        print(f"[APP ERROR] {error_msg}", flush=True)
        training_state['status'] = 'error'
        training_state['error'] = str(e)
        training_state['is_running'] = False

# Routes API
@app.route('/api/start_training', methods=['POST'])
def start_training():
    """Démarre l'entraînement"""
    global training_state
    
    if training_state['is_running']:
        return jsonify({'error': 'Training already running'}), 400
    
    data = request.json
    config = {
        'num_workers': int(data.get('num_workers', 5)),
        'num_rounds': int(data.get('num_rounds', 5)),
        'model_type': data.get('model_type', 'random_forest'),
        'aggregation_method': data.get('aggregation_method', 'average'),
        'consensus_strategy': data.get('consensus_strategy', 'majority'),
        'attack_scenario': data.get('attack_scenario', 'none'),
        'redistribution_strategy': data.get('redistribution_strategy', 'all'),
        'rotation_strategy': data.get('rotation_strategy', 'none'),
        'data_path': 'synthetic_or_data_classified.csv',
        'output_dir': OUTPUT_DIR,
        'realtime_file': REALTIME_FILE
    }
    
    thread = threading.Thread(target=run_federated_learning, args=(config,))
    thread.start()
    
    return jsonify({'status': 'Training started', 'config': config})

@app.route('/api/stop_training', methods=['POST'])
def stop_training():
    """Arrête l'entraînement"""
    global training_state
    training_state['is_running'] = False
    training_state['status'] = 'stopped'
    return jsonify({'status': 'Training stopped'})

@app.route('/api/reset_cache', methods=['POST'])
def reset_cache():
    """Réinitialise toutes les données en cache"""
    global training_state
    
    try:
        # Réinitialiser l'état
        training_state = {
            'is_running': False,
            'status': 'idle',
            'current_round': 0,
            'total_rounds': 0,
            'model_type': '',
            'aggregation_method': '',
            'error': None
        }
        
        # Supprimer les fichiers de cache
        files_to_delete = [
            REALTIME_FILE,
            PROGRESS_FILE,
            BLOCKCHAIN_FILE
        ]
        
        deleted = []
        for file_path in files_to_delete:
            if os.path.exists(file_path):
                os.remove(file_path)
                deleted.append(os.path.basename(file_path))
        
        return jsonify({
            'status': 'success',
            'message': 'Cache cleared successfully',
            'deleted_files': deleted
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/training_status')
def get_training_status():
    """Retourne le statut actuel"""
    return jsonify(training_state)

@app.route('/api/realtime_data')
def get_realtime_data():
    """Retourne les données temps réel"""
    if os.path.exists(REALTIME_FILE):
        with open(REALTIME_FILE, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({'error': 'No data available'}), 404

@app.route('/api/results')
def get_results():
    """Retourne les résultats finaux"""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({'error': 'No results available'}), 404

@app.route('/api/blockchain')
def get_blockchain():
    """Retourne la blockchain complète"""
    if os.path.exists(BLOCKCHAIN_FILE):
        with open(BLOCKCHAIN_FILE, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({'error': 'Blockchain not available'}), 404

@app.route('/api/predict', methods=['POST'])
def predict():
    """Fait une prédiction en utilisant le modèle global entraîné"""
    try:
        # Vérifier que le modèle existe
        if not os.path.exists(MODEL_FILE):
            return jsonify({'error': 'No trained model available. Please train the model first.'}), 404
        
        # Récupérer les features
        data = request.json
        features = data.get('features', [])
        
        if len(features) != 8:
            return jsonify({'error': 'Expected 8 features (Temperature, Humidity, Pressure, PM2.5, PM10, CO2, VOC, Ventilation)'}), 400
        
        # Charger le modèle global
        with open(MODEL_FILE, 'rb') as f:
            model_data = pickle.load(f)
        
        client_models = model_data['client_models']
        client_scalers = model_data['client_scalers']
        class_names = model_data['class_names']
        
        # Convertir les features en array numpy
        X_input = np.array(features).reshape(1, -1)
        
        # Faire des prédictions avec tous les modèles clients
        all_predictions = []
        all_probas = []
        
        for model, scaler in zip(client_models, client_scalers):
            X_scaled = scaler.transform(X_input)
            pred = model.predict(X_scaled)[0]
            all_predictions.append(pred)
            
            # Probabilités si disponible
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X_scaled)[0]
                all_probas.append(proba)
        
        # Vote majoritaire
        final_prediction_idx = np.bincount(all_predictions).argmax()
        final_prediction = class_names[final_prediction_idx]
        
        # Calculer la confiance moyenne
        if all_probas:
            avg_probas = np.mean(all_probas, axis=0)
            confidence = float(avg_probas[final_prediction_idx])
        else:
            # Si pas de probabilités, utiliser le ratio de votes
            vote_count = np.bincount(all_predictions)[final_prediction_idx]
            confidence = float(vote_count / len(all_predictions))
        
        return jsonify({
            'prediction': final_prediction,
            'confidence': confidence,
            'features': features,
            'num_models_used': len(client_models),
            'all_votes': {class_names[i]: int(np.sum(np.array(all_predictions) == i)) for i in range(len(class_names))}
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Prediction error: {str(e)}'}), 500

@app.route('/api/data_split')
def get_data_split():
    """Retourne les informations sur le split des données"""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r') as f:
            data = json.load(f)
            if 'aggregation_history' in data and len(data['aggregation_history']) > 0:
                first_round = data['aggregation_history'][0]
                clients_stats = first_round.get('clients_stats', [])
                
                return jsonify({
                    'num_clients': len(clients_stats),
                    'clients': clients_stats,
                    'total_samples': sum(c['num_samples'] for c in clients_stats)
                })
    
    return jsonify({'error': 'No data available'}), 404

@app.route('/api/security_status')
def get_security_status():
    """Retourne l'état de sécurité et les attaques détectées"""
    # D'abord essayer le fichier en temps réel
    if os.path.exists(REALTIME_FILE):
        try:
            with open(REALTIME_FILE, 'r') as f:
                data = json.load(f)
                
                # Utiliser les données de sécurité du temps réel
                if 'security' in data:
                    security_info = data['security']
                    
                    # Construire l'historique de détection
                    detection_history = []
                    malicious_workers = security_info.get('malicious_workers', [])
                    attack_types = security_info.get('attack_types', {})
                    
                    # Analyser les workers actuels
                    if 'workers' in data:
                        round_num = data.get('round', 0)
                        for worker in data['workers']:
                            worker_id = str(worker.get('id', ''))
                            if worker.get('is_malicious', False):
                                detection = {
                                    'round': round_num,
                                    'worker_id': worker_id,
                                    'accuracy': worker.get('test_accuracy', 0),
                                    'attack_type': worker.get('attack_type', 'unknown'),
                                    'status': 'blocked' if worker.get('blocked', False) else 'suspicious' if worker.get('suspicious', False) else 'malicious'
                                }
                                detection_history.append(detection)
                    
                    # Transformer les pénalités
                    raw_penalties = data.get('penalties', {})
                    reputation_scores = security_info.get('reputation_scores', {})
                    formatted_penalties = {}
                    
                    for worker_id, penalty_list in raw_penalties.items():
                        if penalty_list:
                            total_penalty = sum(p.get('penalty', 0) for p in penalty_list)
                            violations = len(penalty_list)
                            rounds = [p.get('round', 0) for p in penalty_list]
                            current_score = float(reputation_scores.get(str(worker_id), 100))
                            confidence_score = current_score / 100.0
                            
                            if current_score <= 30:
                                vulnerability = 'CRITICAL'
                            elif current_score <= 50:
                                vulnerability = 'HIGH'
                            elif current_score <= 70:
                                vulnerability = 'MEDIUM'
                            else:
                                vulnerability = 'LOW'
                            
                            penalty_details = []
                            for p in penalty_list:
                                penalty_details.append({
                                    'round': p.get('round', 0),
                                    'penalty': p.get('penalty', 0),
                                    'reasons': p.get('reasons', []),
                                    'old_score': p.get('old_score', 100),
                                    'new_score': p.get('new_score', 100)
                                })
                            
                            formatted_penalties[worker_id] = {
                                'total_penalty': total_penalty,
                                'violations': violations,
                                'rounds': sorted(rounds),
                                'current_score': current_score,
                                'confidence_score': confidence_score,
                                'vulnerability': vulnerability,
                                'penalty_details': penalty_details
                            }
                    
                    security_data = {
                        'attack_scenario': security_info.get('attack_scenario', 'none'),
                        'malicious_workers': malicious_workers,
                        'attack_types': attack_types,
                        'penalties': formatted_penalties,
                        'blocked_workers': security_info.get('blocked_workers', []),
                        'suspicious_workers': security_info.get('suspicious_workers', []),
                        'reputation_scores': security_info.get('reputation_scores', {}),
                        'detection_history': detection_history
                    }
                    
                    return jsonify(security_data)
        except Exception as e:
            print(f"Error reading realtime file: {e}")
    
    # Fallback sur le fichier de progression complet
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r') as f:
                data = json.load(f)
                
                # Utiliser les données de sécurité sauvegardées
                if 'security' in data:
                    security_info = data['security']
                    
                    # Construire l'historique de détection à partir des informations d'attaque
                    detection_history = []
                    malicious_workers = security_info.get('malicious_workers', [])
                    attack_types = security_info.get('attack_types', {})
                    
                    # Analyser l'historique d'agrégation
                    if 'aggregation_history' in data:
                        for round_data in data['aggregation_history']:
                            round_num = round_data.get('round', 0)
                            clients = round_data.get('clients_stats', [])
                            
                            # Pour chaque worker malveillant, créer une entrée de détection
                            for client in clients:
                                client_id = str(client.get('client_id', ''))
                                if int(client_id) in malicious_workers or client_id in attack_types:
                                    accuracy = client.get('test_accuracy', 0)
                                    detection = {
                                        'round': round_num,
                                        'worker_id': client_id,
                                        'accuracy': accuracy,
                                        'attack_type': attack_types.get(client_id, 'unknown'),
                                        'status': 'malicious'
                                    }
                                    detection_history.append(detection)
                    
                    # Transformer les pénalités au format attendu par le dashboard
                    raw_penalties = security_info.get('penalties', {})
                    reputation_scores = security_info.get('reputation_scores', {})
                    formatted_penalties = {}
                    
                    for worker_id, penalty_list in raw_penalties.items():
                        if penalty_list:  # Si le worker a des pénalités
                            total_penalty = sum(p.get('penalty', 0) for p in penalty_list)
                            violations = len(penalty_list)
                            rounds = [p.get('round', 0) for p in penalty_list]
                            
                            # Calculer le score de confiance (0-100)
                            current_score = float(reputation_scores.get(str(worker_id), 100))
                            confidence_score = current_score / 100.0  # Normaliser à 0-1
                            
                            # Déterminer le niveau de vulnérabilité
                            if current_score <= 30:
                                vulnerability = 'CRITICAL'
                            elif current_score <= 50:
                                vulnerability = 'HIGH'
                            elif current_score <= 70:
                                vulnerability = 'MEDIUM'
                            else:
                                vulnerability = 'LOW'
                            
                            # Détails des pénalités par round
                            penalty_details = []
                            for p in penalty_list:
                                penalty_details.append({
                                    'round': p.get('round', 0),
                                    'penalty': p.get('penalty', 0),
                                    'reasons': p.get('reasons', []),
                                    'old_score': p.get('old_score', 100),
                                    'new_score': p.get('new_score', 100)
                                })
                            
                            formatted_penalties[worker_id] = {
                                'total_penalty': total_penalty,
                                'violations': violations,
                                'rounds': sorted(rounds),
                                'current_score': current_score,
                                'confidence_score': confidence_score,
                                'vulnerability': vulnerability,
                                'penalty_details': penalty_details
                            }
                    
                    # Préparer la réponse
                    security_data = {
                        'attack_scenario': security_info.get('attack_scenario', 'none'),
                        'malicious_workers': malicious_workers,
                        'attack_types': attack_types,
                        'penalties': formatted_penalties,
                        'blocked_workers': security_info.get('blocked_workers', []),
                        'suspicious_workers': security_info.get('suspicious_workers', []),
                        'reputation_scores': security_info.get('reputation_scores', {}),
                        'detection_history': detection_history
                    }
                    
                    return jsonify(security_data)
                
                # Fallback: pas de données de sécurité
                return jsonify({
                    'attack_scenario': 'none',
                    'malicious_workers': [],
                    'attack_types': {},
                    'penalties': {},
                    'blocked_workers': [],
                    'suspicious_workers': [],
                    'reputation_scores': {},
                    'detection_history': []
                })
                
        except Exception as e:
            return jsonify({'error': f'Error loading security data: {str(e)}'}), 500
    
    return jsonify({
        'attack_scenario': 'none',
        'malicious_workers': [],
        'attack_types': {},
        'penalties': {},
        'blocked_workers': [],
        'suspicious_workers': [],
        'reputation_scores': {},
        'detection_history': []
    })

@app.route('/')
def index():
    """Page principale"""
    try:
        with open('dashboard_complete.html', 'r', encoding='utf-8') as f:
            return render_template_string(f.read())
    except Exception as e:
        return f"Error loading dashboard: {str(e)}", 500

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 Complete Federated Learning Dashboard V2")
    print("=" * 70)
    print(f"📊 Dashboard URL: http://localhost:5000")
    print(f"📁 Output Directory: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 70)
    print("\n💡 New Features:")
    print("  ✅ Multiple model types (Random Forest, SVM, Logistic Regression)")
    print("  ✅ Aggregation methods (Average, Max, Median, Weighted)")
    print("  ✅ Blockchain explorer")
    print("  ✅ Data split visualization")
    print("  ✅ Real-time prediction interface")
    print("  ✅ Enhanced consensus visualization")
    print("  ✅ Worker parameter details")
    print("\n🎮 Ready!\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
