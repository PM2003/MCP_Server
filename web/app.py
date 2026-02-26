"""
WarGaming Web Server — Flask Backend
Run: python web/app.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, jsonify, request, session
from engine.game_state import GameState
from engine.scenario_loader import ScenarioLoader
from engine.command_simulator import CommandSimulator
import json

app = Flask(__name__)
app.secret_key = 'wargaming-secret-root-mafia-2025'

scenario_loader = ScenarioLoader()
command_sim = CommandSimulator()

SCENARIO_LIST = [
    {"id": "s01", "title": "Operation Phantom Mail",  "subtitle": "Social Engineering",    "difficulty": 2, "color": "#00ff41"},
    {"id": "s02", "title": "Ghost in the Network",    "subtitle": "Network Pentest",        "difficulty": 3, "color": "#ff6b35"},
    {"id": "s03", "title": "Web of Lies",             "subtitle": "Web App Attacks",        "difficulty": 3, "color": "#4ecdc4"},
    {"id": "s04", "title": "Ransomware Rising",       "subtitle": "Malware/Ransomware",     "difficulty": 4, "color": "#ff0000"},
    {"id": "s05", "title": "The Flag Hunt",           "subtitle": "CTF Challenges",         "difficulty": 3, "color": "#ffd700"},
    {"id": "s06", "title": "The Mole",               "subtitle": "Insider Threat",          "difficulty": 5, "color": "#9b59b6"}
]


@app.route('/')
def index():
    return render_template('index.html', scenarios=SCENARIO_LIST)


@app.route('/game/<scenario_id>')
def game(scenario_id):
    player = session.get('player', 'Anonymous')
    return render_template('game.html', scenario_id=scenario_id, player=player)


@app.route('/api/init', methods=['POST'])
def init_player():
    data = request.json
    player_name = data.get('player_name', 'Anonymous')
    session['player'] = player_name
    state = GameState(player_name)
    session['state'] = state.to_dict()
    return jsonify({"status": "ok", "player": player_name})


@app.route('/api/scenario/<scenario_id>/start', methods=['GET'])
def start_scenario(scenario_id):
    try:
        data = scenario_loader.load(scenario_id)
        node = scenario_loader.get_node('start')
        meta = scenario_loader.get_metadata()
        return jsonify({
            "status": "ok",
            "metadata": meta,
            "node": node
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 404


@app.route('/api/scenario/<scenario_id>/node/<node_id>', methods=['GET'])
def get_node(scenario_id, node_id):
    try:
        scenario_loader.load(scenario_id)
        node = scenario_loader.get_node(node_id)
        if not node:
            return jsonify({"status": "error", "message": "Node not found"}), 404
        return jsonify({"status": "ok", "node": node})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/command/simulate', methods=['POST'])
def simulate_command():
    data = request.json
    command = data.get('command', '')
    params = data.get('params', {})
    output = command_sim.simulate(command, params)
    return jsonify({"status": "ok", "output": output})


@app.route('/api/state/update', methods=['POST'])
def update_state():
    data = request.json
    state_data = session.get('state', {})
    player_name = state_data.get('player_name', 'Anonymous')
    state = GameState(player_name)
    state.score = state_data.get('score', 0)
    state.stealth = state_data.get('stealth', 100)

    score_delta = data.get('score', 0)
    stealth_delta = data.get('stealth', 0)
    flag = data.get('flag')

    state.update_score(score_delta)
    result = state.update_stealth(stealth_delta)

    if flag:
        state.add_flag(flag)

    session['state'] = state.to_dict()
    return jsonify({
        "status": result,
        "score": state.score,
        "stealth": state.stealth,
        "stealth_status": state.get_stealth_status(),
        "flags": state.flags
    })


@app.route('/api/scenarios', methods=['GET'])
def list_scenarios():
    return jsonify(SCENARIO_LIST)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
