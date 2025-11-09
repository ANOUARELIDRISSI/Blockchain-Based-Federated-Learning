"""
Serveur web Flask interactif pour l'apprentissage fédéré
Permet de lancer l'entraînement depuis le web et voir la progression en temps réel
"""
import os
import json
import threading
import time
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS

# Import du module FL
import sys
sys.path.append(os.path.dirname(__file__))

app = Flask(__name__)
CORS(app)

# Chemins des fichiers
OUTPUT_DIR = 'outputs/federated'
PROGRESS_FILE = os.path.join(OUTPUT_DIR, 'fl_progress.json')
REALTIME_FILE = os.path.join(OUTPUT_DIR, 'realtime_progress.json')
BLOCKCHAIN_FILE = os.path.join(OUTPUT_DIR, 'blockchain.json')

# État global du training
training_state = {
    'is_running': False,
    'current_round': 0,
    'total_rounds': 0,
    'status': 'idle',
    'error': None
}

def run_federated_learning(num_workers=5, num_rounds=5):
    """Exécute l'apprentissage fédéré dans un thread séparé"""
    global training_state
    
    try:
        training_state['is_running'] = True
        training_state['status'] = 'running'
        training_state['total_rounds'] = num_rounds
        training_state['error'] = None
        
        # Import et exécution
        from federated_learning_ml import main_with_config
        
        # Configuration
        config = {
            'num_clients': num_workers,
            'num_rounds': num_rounds,
            'data_path': 'synthetic_or_data_classified.csv',
            'output_dir': OUTPUT_DIR,
            'realtime_file': REALTIME_FILE
        }
        
        # Exécuter
        main_with_config(config, callback=update_training_state)
        
        training_state['status'] = 'completed'
        training_state['is_running'] = False
        
    except Exception as e:
        training_state['status'] = 'error'
        training_state['error'] = str(e)
        training_state['is_running'] = False

def update_training_state(round_num, data):
    """Callback pour mettre à jour l'état en temps réel"""
    global training_state
    training_state['current_round'] = round_num
    
    # Sauvegarder les données en temps réel
    with open(REALTIME_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# HTML Template avec interface de contrôle
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Federated Learning Dashboard</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        :root {
            --primary: #2c3e50;
            --secondary: #3498db;
            --success: #27ae60;
            --warning: #f39c12;
            --danger: #e74c3c;
            --bg: #ecf0f1;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: var(--bg);
            color: var(--primary);
            line-height: 1.6;
        }
        
        .container { max-width: 1800px; margin: 0 auto; padding: 20px; }
        
        header {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        header h1 {
            font-size: 2em;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .control-panel {
            background: white;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .control-panel h2 {
            color: var(--primary);
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .controls-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .control-item label {
            display: block;
            font-weight: 600;
            margin-bottom: 5px;
            color: var(--primary);
        }
        
        .control-item input {
            width: 100%;
            padding: 10px;
            border: 2px solid #ddd;
            border-radius: 6px;
            font-size: 1em;
        }
        
        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 6px;
            font-size: 1.1em;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 10px;
            transition: all 0.3s;
            font-weight: 600;
        }
        
        .btn-primary {
            background: var(--success);
            color: white;
        }
        
        .btn-primary:hover { background: #229954; }
        
        .btn-danger {
            background: var(--danger);
            color: white;
        }
        
        .btn-danger:hover { background: #c0392b; }
        
        .btn:disabled {
            background: #95a5a6;
            cursor: not-allowed;
        }
        
        .status-bar {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .status-bar h3 {
            color: var(--primary);
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .progress-bar {
            background: #e9ecef;
            border-radius: 10px;
            height: 40px;
            overflow: hidden;
            position: relative;
            margin: 15px 0;
        }
        
        .progress-fill {
            background: linear-gradient(90deg, var(--secondary), var(--success));
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            transition: width 0.5s ease;
            font-size: 1.1em;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .stat-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid var(--secondary);
        }
        
        .stat-label {
            font-size: 0.9em;
            color: #7f8c8d;
            margin-bottom: 5px;
        }
        
        .stat-value {
            font-size: 1.5em;
            font-weight: bold;
            color: var(--primary);
        }
        
        .card {
            background: white;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .card h2 {
            color: var(--primary);
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
            border-bottom: 2px solid #bdc3c7;
            padding-bottom: 10px;
        }
        
        .workers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 15px;
        }
        
        .worker-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid var(--success);
            transition: all 0.3s ease;
        }
        
        .worker-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 20px rgba(52, 152, 219, 0.3);
            background: #ffffff;
            border-left-color: var(--secondary);
        }
        
        .worker-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .worker-name {
            font-weight: bold;
            font-size: 1.1em;
            color: var(--primary);
        }
        
        .worker-score {
            background: var(--success);
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.9em;
            font-weight: bold;
        }
        
        .worker-score.penalized {
            background: var(--danger);
        }
        
        .data-row {
            display: flex;
            justify-content: space-between;
            padding: 5px 0;
            border-bottom: 1px solid #dee2e6;
        }
        
        .data-row:last-child { border-bottom: none; }
        
        .scrollable {
            max-height: 600px;
            overflow-y: auto;
        }
        
        .scrollable::-webkit-scrollbar { width: 8px; }
        .scrollable::-webkit-scrollbar-track { background: #f1f1f1; border-radius: 10px; }
        .scrollable::-webkit-scrollbar-thumb { background: var(--secondary); border-radius: 10px; }
        
        .consensus-section {
            background: linear-gradient(135deg, #e67e22, #d35400);
            color: white;
            padding: 20px;
            border-radius: 8px;
            margin-top: 20px;
        }
        
        .consensus-section h4 {
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .penalty-item {
            background: rgba(255,255,255,0.1);
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 10px;
        }
        
        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        
        .spinner {
            animation: spin 1s linear infinite;
        }
        
        /* Modal styles */
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
            animation: fadeIn 0.3s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .modal-content {
            background-color: white;
            margin: 5% auto;
            padding: 30px;
            border-radius: 10px;
            width: 80%;
            max-width: 800px;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            animation: slideDown 0.3s;
        }
        
        @keyframes slideDown {
            from { transform: translateY(-50px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
            padding-bottom: 15px;
            border-bottom: 2px solid var(--border-color);
        }
        
        .modal-header h2 {
            color: var(--primary);
            margin: 0;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .close-btn {
            font-size: 28px;
            font-weight: bold;
            color: #aaa;
            cursor: pointer;
            background: none;
            border: none;
            transition: color 0.3s;
        }
        
        .close-btn:hover {
            color: #000;
        }
        
        .param-detail {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            margin: 10px 0;
            border-left: 4px solid var(--secondary);
        }
        
        .param-detail h4 {
            color: var(--primary);
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .param-grid-modal {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin-top: 10px;
        }
        
        .param-box {
            background: white;
            padding: 12px;
            border-radius: 6px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .param-box-label {
            font-size: 0.9em;
            color: var(--text-secondary);
            margin-bottom: 5px;
        }
        
        .param-box-value {
            font-size: 1.3em;
            font-weight: bold;
            color: var(--primary);
        }
        
        .feature-importance-list {
            list-style: none;
            padding: 0;
        }
        
        .feature-importance-list li {
            background: white;
            padding: 10px;
            margin: 5px 0;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .importance-bar {
            height: 8px;
            background: var(--secondary);
            border-radius: 4px;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>
                <i class="fas fa-network-wired"></i>
                Interactive Federated Learning Dashboard
            </h1>
            <p>Train, Monitor, and Analyze in Real-Time</p>
        </header>
        
        <!-- Control Panel -->
        <div class="control-panel">
            <h2><i class="fas fa-sliders-h"></i> Training Controls</h2>
            <div class="controls-grid">
                <div class="control-item">
                    <label><i class="fas fa-users"></i> Number of Workers</label>
                    <input type="number" id="numWorkers" value="5" min="2" max="10">
                </div>
                <div class="control-item">
                    <label><i class="fas fa-sync-alt"></i> Number of Rounds</label>
                    <input type="number" id="numRounds" value="5" min="1" max="20">
                </div>
            </div>
            <div style="display: flex; gap: 15px; margin-top: 20px;">
                <button class="btn btn-primary" id="startBtn" onclick="startTraining()">
                    <i class="fas fa-play"></i> Start Training
                </button>
                <button class="btn btn-danger" id="stopBtn" onclick="stopTraining()" disabled>
                    <i class="fas fa-stop"></i> Stop Training
                </button>
            </div>
        </div>
        
        <!-- Status Bar -->
        <div class="status-bar" id="statusBar">
            <h3><i class="fas fa-info-circle"></i> Training Status</h3>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">Status</div>
                    <div class="stat-value" id="trainingStatus">Idle</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Current Round</div>
                    <div class="stat-value" id="currentRound">0</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Total Rounds</div>
                    <div class="stat-value" id="totalRounds">0</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Current Accuracy</div>
                    <div class="stat-value" id="currentAccuracy">-</div>
                </div>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" id="progressFill" style="width: 0%">0%</div>
            </div>
        </div>
        
        <!-- Real-time Workers Display -->
        <div class="card" id="workersCard" style="display: none;">
            <h2><i class="fas fa-server"></i> Workers Real-Time Performance</h2>
            <div class="workers-grid" id="workersGrid"></div>
            
            <!-- Consensus & Penalties -->
            <div class="consensus-section" id="consensusSection" style="display: none;">
                <h4><i class="fas fa-gavel"></i> Consensus Mechanism & Penalties</h4>
                <div id="penaltiesContent"></div>
            </div>
        </div>
        
        <!-- Parameters Sent to Aggregator -->
        <div class="card" id="parametersCard" style="display: none;">
            <h2><i class="fas fa-exchange-alt"></i> Parameters Exchange</h2>
            <div class="scrollable" id="parametersContent"></div>
        </div>
        
        <!-- Final Results -->
        <div class="card" id="resultsCard" style="display: none;">
            <h2><i class="fas fa-chart-line"></i> Training Results</h2>
            <div id="resultsContent"></div>
        </div>
    </div>

    <!-- Worker Details Modal -->
    <div id="workerModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2 id="modalTitle">⚙️ Worker Details</h2>
                <button class="close-btn" onclick="closeModal()">&times;</button>
            </div>
            <div id="modalBody"></div>
        </div>
    </div>
    
    <script>
        let updateInterval = null;
        
        async function startTraining() {
            const numWorkers = document.getElementById('numWorkers').value;
            const numRounds = document.getElementById('numRounds').value;
            
            document.getElementById('startBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
            
            try {
                const response = await fetch('/api/start_training', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        num_workers: parseInt(numWorkers),
                        num_rounds: parseInt(numRounds)
                    })
                });
                
                const data = await response.json();
                console.log('Training started:', data);
                
                // Start polling for updates
                updateInterval = setInterval(updateStatus, 1000);
                
            } catch (error) {
                console.error('Error starting training:', error);
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
            }
        }
        
        async function stopTraining() {
            if (updateInterval) {
                clearInterval(updateInterval);
                updateInterval = null;
            }
            
            document.getElementById('startBtn').disabled = false;
            document.getElementById('stopBtn').disabled = true;
            
            try {
                await fetch('/api/stop_training', {method: 'POST'});
            } catch (error) {
                console.error('Error stopping training:', error);
            }
        }
        
        async function updateStatus() {
            try {
                const response = await fetch('/api/training_status');
                const data = await response.json();
                
                // Update status display
                document.getElementById('trainingStatus').textContent = data.status;
                document.getElementById('currentRound').textContent = data.current_round;
                document.getElementById('totalRounds').textContent = data.total_rounds;
                
                // Update progress bar
                const progress = data.total_rounds > 0 ? 
                    (data.current_round / data.total_rounds * 100) : 0;
                document.getElementById('progressFill').style.width = progress + '%';
                document.getElementById('progressFill').textContent = progress.toFixed(0) + '%';
                
                // Load real-time data if training
                if (data.is_running) {
                    await loadRealtimeData();
                }
                
                // If completed, stop polling and load final results
                if (data.status === 'completed') {
                    clearInterval(updateInterval);
                    document.getElementById('startBtn').disabled = false;
                    document.getElementById('stopBtn').disabled = true;
                    await loadFinalResults();
                }
                
            } catch (error) {
                console.error('Error updating status:', error);
            }
        }
        
        async function loadRealtimeData() {
            try {
                const response = await fetch('/api/realtime_data');
                if (!response.ok) return;
                
                const data = await response.json();
                
                // Show workers card
                document.getElementById('workersCard').style.display = 'block';
                
                // Update workers display
                if (data.workers) {
                    displayWorkers(data.workers);
                }
                
                // Update current accuracy
                if (data.global_accuracy) {
                    document.getElementById('currentAccuracy').textContent = 
                        (data.global_accuracy * 100).toFixed(2) + '%';
                }
                
                // Show parameters if available
                if (data.parameters_sent) {
                    document.getElementById('parametersCard').style.display = 'block';
                    displayParameters(data.parameters_sent, data.aggregated_params);
                }
                
                // Show consensus if available
                if (data.consensus_data) {
                    document.getElementById('consensusSection').style.display = 'block';
                    displayConsensus(data.consensus_data);
                }
                
            } catch (error) {
                console.error('Error loading realtime data:', error);
            }
        }
        
        function displayWorkers(workers) {
            const grid = document.getElementById('workersGrid');
            grid.innerHTML = workers.map(worker => `
                <div class="worker-card" onclick="showWorkerDetails(${worker.id})" style="cursor: pointer; transition: all 0.3s;">
                    <div class="worker-header">
                        <span class="worker-name">
                            <i class="fas fa-laptop"></i> Worker ${worker.id}
                        </span>
                        <span class="worker-score ${worker.penalized ? 'penalized' : ''}">
                            Score: ${(worker.score * 100).toFixed(1)}%
                        </span>
                    </div>
                    <div class="data-row">
                        <span>Test Accuracy</span>
                        <strong>${(worker.test_accuracy * 100).toFixed(2)}%</strong>
                    </div>
                    <div class="data-row">
                        <span>Training Samples</span>
                        <strong>${worker.num_samples.toLocaleString()}</strong>
                    </div>
                    <div class="data-row">
                        <span>Training Time</span>
                        <strong>${worker.training_time.toFixed(3)}s</strong>
                    </div>
                    ${worker.penalized ? `
                        <div style="background: #e74c3c; color: white; padding: 8px; border-radius: 4px; margin-top: 10px; text-align: center;">
                            <i class="fas fa-exclamation-triangle"></i> PENALIZED
                        </div>
                    ` : ''}
                    <div style="margin-top: 10px; text-align: center; color: #3498db; font-size: 0.9em;">
                        <i class="fas fa-info-circle"></i> Click for details
                    </div>
                </div>
            `).join('');
        }
        
        function displayParameters(params_sent, aggregated) {
            const content = document.getElementById('parametersContent');
            let html = '<h3><i class="fas fa-upload"></i> Parameters Sent by Workers</h3>';
            html += '<div class="workers-grid">';
            
            params_sent.forEach(param => {
                html += `
                    <div class="worker-card" style="border-left: 4px solid #e67e22;">
                        <div class="worker-name" style="color: #d35400;">
                            <i class="fas fa-paper-plane"></i> Worker ${param.client_id} → Aggregator
                        </div>
                        <div class="data-row">
                            <span>Estimators</span>
                            <strong>${param.n_estimators}</strong>
                        </div>
                        <div class="data-row">
                            <span>Max Depth</span>
                            <strong>${param.max_depth}</strong>
                        </div>
                        <div style="margin-top: 10px; font-size: 0.9em;">
                            <strong>Top Feature Importances:</strong><br>
                            ${param.feature_importances.slice(0, 3).map((imp, idx) => 
                                `Feature ${idx+1}: ${imp.toFixed(4)}`
                            ).join('<br>')}
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
            
            if (aggregated) {
                html += `
                    <div style="background: linear-gradient(135deg, #27ae60, #229954); color: white; padding: 20px; border-radius: 8px; margin-top: 20px;">
                        <h3><i class="fas fa-cog"></i> Aggregated Parameters</h3>
                        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-top: 15px;">
                            ${aggregated.aggregated_feature_importances.slice(0, 5).map((imp, idx) => `
                                <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 6px; text-align: center;">
                                    <div style="font-size: 0.9em; opacity: 0.9;">Feature ${idx+1}</div>
                                    <div style="font-size: 1.3em; font-weight: bold;">${imp.toFixed(4)}</div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                `;
            }
            
            content.innerHTML = html;
        }
        
        function displayConsensus(consensus) {
            const content = document.getElementById('penaltiesContent');
            content.innerHTML = `
                <div class="penalty-item">
                    <strong>Consensus Threshold:</strong> ${(consensus.threshold * 100).toFixed(1)}%<br>
                    <strong>Average Worker Accuracy:</strong> ${(consensus.avg_accuracy * 100).toFixed(2)}%<br>
                    <strong>Penalized Workers:</strong> ${consensus.penalized_workers.length}
                </div>
                ${consensus.penalized_workers.map(w => `
                    <div class="penalty-item">
                        <i class="fas fa-exclamation-triangle"></i> 
                        <strong>Worker ${w.id}</strong> penalized<br>
                        Reason: Accuracy ${(w.accuracy * 100).toFixed(2)}% below threshold ${(w.threshold * 100).toFixed(1)}%
                    </div>
                `).join('')}
            `;
        }
        
        async function loadFinalResults() {
            document.getElementById('resultsCard').style.display = 'block';
            // Load final FL results
            try {
                const response = await fetch('/api/results');
                const data = await response.json();
                
                const content = document.getElementById('resultsContent');
                content.innerHTML = `
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-label">Total Rounds</div>
                            <div class="stat-value">${data.num_rounds}</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-label">Total Workers</div>
                            <div class="stat-value">${data.num_clients}</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-label">Initial Accuracy</div>
                            <div class="stat-value">${(data.initial_accuracy * 100).toFixed(2)}%</div>
                        </div>
                        <div class="stat-card" style="border-left: 4px solid var(--success);">
                            <div class="stat-label">Final Accuracy</div>
                            <div class="stat-value">${(data.final_accuracy * 100).toFixed(2)}%</div>
                        </div>
                    </div>
                `;
            } catch (error) {
                console.error('Error loading results:', error);
            }
        }
        
        // Initialize on load
        window.addEventListener('load', function() {
            updateStatus();
        });
        
        // Worker details modal functions
        let currentRealtimeData = null;
        
        async function showWorkerDetails(workerId) {
            if (!currentRealtimeData || !currentRealtimeData.parameters_sent) {
                alert('⚠️ No worker data available. Please start training first.');
                return;
            }
            
            // Find worker data
            const workerData = currentRealtimeData.workers.find(w => w.id === workerId);
            const paramData = currentRealtimeData.parameters_sent.find(p => p.client_id === workerId);
            
            if (!workerData || !paramData) {
                alert('⚠️ Worker data not found.');
                return;
            }
            
            // Build modal content
            document.getElementById('modalTitle').innerHTML = 
                `⚙️ Worker ${workerId} - Detailed Parameters`;
            
            let html = '';
            
            // Worker Status
            html += `
                <div class="param-detail">
                    <h4><i class="fas fa-info-circle"></i> Worker Status</h4>
                    <div class="param-grid-modal">
                        <div class="param-box">
                            <div class="param-box-label">Worker ID</div>
                            <div class="param-box-value">${workerData.id}</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Test Accuracy</div>
                            <div class="param-box-value">${(workerData.test_accuracy * 100).toFixed(2)}%</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Consensus Score</div>
                            <div class="param-box-value ${workerData.penalized ? 'penalized' : ''}">${(workerData.score * 100).toFixed(1)}%</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Training Samples</div>
                            <div class="param-box-value">${workerData.num_samples.toLocaleString()}</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Training Time</div>
                            <div class="param-box-value">${workerData.training_time.toFixed(3)}s</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Status</div>
                            <div class="param-box-value" style="color: ${workerData.penalized ? '#e74c3c' : '#27ae60'}">
                                ${workerData.penalized ? '⚠️ PENALIZED' : '✓ OK'}
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // Model Configuration
            html += `
                <div class="param-detail">
                    <h4><i class="fas fa-cogs"></i> Model Configuration</h4>
                    <div class="param-grid-modal">
                        <div class="param-box">
                            <div class="param-box-label">Estimators</div>
                            <div class="param-box-value">${paramData.n_estimators}</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Max Depth</div>
                            <div class="param-box-value">${paramData.max_depth}</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Features</div>
                            <div class="param-box-value">${paramData.n_features}</div>
                        </div>
                        <div class="param-box">
                            <div class="param-box-label">Classes</div>
                            <div class="param-box-value">${paramData.n_classes}</div>
                        </div>
                    </div>
                </div>
            `;
            
            // Feature Importances
            if (paramData.feature_importances) {
                const features = ['CO(GT)', 'PT08.S1(CO)', 'NMHC(GT)', 'C6H6(GT)', 
                                'PT08.S2(NMHC)', 'NOx(GT)', 'PT08.S3(NOx)', 'NO2(GT)'];
                
                // Sort features by importance
                const importanceData = paramData.feature_importances
                    .map((imp, idx) => ({name: features[idx] || `Feature ${idx}`, value: imp}))
                    .sort((a, b) => b.value - a.value);
                
                html += `
                    <div class="param-detail">
                        <h4><i class="fas fa-chart-bar"></i> Feature Importances (Sent to Aggregator)</h4>
                        <ul class="feature-importance-list">
                `;
                
                importanceData.forEach((feat, idx) => {
                    const percentage = (feat.value * 100).toFixed(2);
                    html += `
                        <li>
                            <div style="flex: 1;">
                                <strong>${feat.name}</strong>
                                <div class="importance-bar" style="width: ${percentage}%; max-width: 100%;"></div>
                            </div>
                            <span style="font-weight: bold; color: var(--secondary);">${percentage}%</span>
                        </li>
                    `;
                });
                
                html += `
                        </ul>
                    </div>
                `;
            }
            
            // Data Distribution
            if (workerData.data_distribution) {
                html += `
                    <div class="param-detail">
                        <h4><i class="fas fa-database"></i> Training Data Distribution</h4>
                        <div class="param-grid-modal">
                `;
                
                Object.entries(workerData.data_distribution).forEach(([className, count]) => {
                    html += `
                        <div class="param-box">
                            <div class="param-box-label">${className}</div>
                            <div class="param-box-value">${count} samples</div>
                        </div>
                    `;
                });
                
                html += `
                        </div>
                    </div>
                `;
            }
            
            document.getElementById('modalBody').innerHTML = html;
            document.getElementById('workerModal').style.display = 'block';
        }
        
        function closeModal() {
            document.getElementById('workerModal').style.display = 'none';
        }
        
        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById('workerModal');
            if (event.target === modal) {
                closeModal();
            }
        }
        
        // Store realtime data globally for modal access
        const originalLoadRealtimeData = loadRealtimeData;
        async function loadRealtimeData() {
            await originalLoadRealtimeData();
            try {
                const response = await fetch('/api/realtime_data');
                const data = await response.json();
                currentRealtimeData = data;
            } catch (error) {
                console.error('Error storing realtime data:', error);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Page principale"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/start_training', methods=['POST'])
def start_training():
    """Démarre l'entraînement fédéré"""
    global training_state
    
    if training_state['is_running']:
        return jsonify({'error': 'Training already running'}), 400
    
    data = request.json
    num_workers = data.get('num_workers', 5)
    num_rounds = data.get('num_rounds', 5)
    
    # Démarrer dans un thread séparé
    thread = threading.Thread(target=run_federated_learning, args=(num_workers, num_rounds))
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started', 'num_workers': num_workers, 'num_rounds': num_rounds})

@app.route('/api/stop_training', methods=['POST'])
def stop_training():
    """Arrête l'entraînement"""
    global training_state
    training_state['status'] = 'stopped'
    return jsonify({'status': 'stopped'})

@app.route('/api/training_status')
def get_training_status():
    """Retourne l'état actuel de l'entraînement"""
    return jsonify(training_state)

@app.route('/api/realtime_data')
def get_realtime_data():
    """Retourne les données en temps réel"""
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

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 Interactive Federated Learning Dashboard")
    print("=" * 70)
    print(f"📊 Dashboard URL: http://localhost:5000")
    print(f"📁 Data Directory: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 70)
    print("\n💡 Features:")
    print("  ✅ Start training from web interface")
    print("  ✅ Real-time progress monitoring")
    print("  ✅ Worker performance tracking")
    print("  ✅ Parameters visualization")
    print("  ✅ Consensus mechanism with penalties")
    print("\n🎮 Ready to start training from the web!\n")
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
