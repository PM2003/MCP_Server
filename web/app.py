"""
WarGaming Web Server — Flask Backend
Run: python web/app.py
"""
import sys
import os

# CRITICAL: set working directory to project root so all paths resolve correctly
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from flask import Flask, render_template, jsonify, request, session
from engine.game_state import GameState
from engine.scenario_loader import ScenarioLoader
from engine.command_simulator import CommandSimulator

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), 'static')
)
app.secret_key = 'wargaming-rootmafia-pm2003-2025'

scenario_loader = ScenarioLoader()
command_sim = CommandSimulator()

SCENARIO_LIST = [
    {"id":"s01","title":"Operation Phantom Mail",  "subtitle":"Social Engineering / Phishing",   "difficulty":2,"color":"#00ff41","icon":"📧"},
    {"id":"s02","title":"Ghost in the Network",    "subtitle":"Network Penetration Testing",      "difficulty":3,"color":"#ff6b35","icon":"👻"},
    {"id":"s03","title":"Web of Lies",             "subtitle":"Web App Attacks (SQLi / XSS)",    "difficulty":3,"color":"#4ecdc4","icon":"🕷️"},
    {"id":"s04","title":"Ransomware Rising",       "subtitle":"Malware & Ransomware Deployment",  "difficulty":4,"color":"#ff0040","icon":"☣️"},
    {"id":"s05","title":"The Flag Hunt",           "subtitle":"CTF-Style Challenges",             "difficulty":3,"color":"#ffd700","icon":"🚩"},
    {"id":"s06","title":"The Mole",               "subtitle":"Insider Threat Scenario",          "difficulty":5,"color":"#9b59b6","icon":"🕵️"},
    {"id":"s07","title":"Operation Sky Phantom",   "subtitle":"Airport ATC System Hijack",        "difficulty":5,"color":"#00d4ff","icon":"✈️"},
    {"id":"s08","title":"Black Vault",             "subtitle":"SWIFT Network Bank Heist",         "difficulty":5,"color":"#ff9500","icon":"🏦"},
]


@app.route('/')
def index():
    return render_template('index.html', scenarios=SCENARIO_LIST)


@app.route('/game/<scenario_id>')
def game(scenario_id):
    return render_template('game.html', scenario_id=scenario_id)


@app.route('/api/init', methods=['POST'])
def init_player():
    data = request.json or {}
    player_name = data.get('player_name', 'Anonymous')[:30]
    session['player'] = player_name
    session['state'] = GameState(player_name).to_dict()
    return jsonify({"status": "ok", "player": player_name})


@app.route('/api/scenario/<scenario_id>/start')
def start_scenario(scenario_id):
    try:
        scenario_loader.load(scenario_id)
        node = scenario_loader.get_node('start')
        meta = scenario_loader.get_metadata()
        return jsonify({"status": "ok", "metadata": meta, "node": node})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 404


@app.route('/api/scenario/<scenario_id>/node/<node_id>')
def get_node(scenario_id, node_id):
    try:
        scenario_loader.load(scenario_id)
        node = scenario_loader.get_node(node_id)
        if not node:
            return jsonify({"status": "error", "message": "Node not found"}), 404
        return jsonify({"status": "ok", "node": node})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/terminal', methods=['POST'])
def terminal_command():
    """Handle interactive terminal commands and check mission objectives."""
    data = request.json or {}
    command = data.get('command', '').strip()
    scenario_id = data.get('scenario_id', '')
    node_id = data.get('node_id', '')
    params = data.get('params', {})

    if not command:
        return jsonify({"output": "", "unlocked": False})

    # Simulate command output
    output = command_sim.simulate(command, params)

    # Check if command unlocks current node's objective
    unlocked = False
    unlock_message = ""
    try:
        scenario_loader.load(scenario_id)
        node = scenario_loader.get_node(node_id)
        if node:
            unlock_cmds = node.get('unlock_commands', [])
            cmd_lower = command.lower()
            if any(u.lower() in cmd_lower for u in unlock_cmds):
                unlocked = True
                unlock_message = node.get('unlock_message', '✅ OBJECTIVE COMPLETE — Choose your next move.')
    except Exception:
        pass

    return jsonify({
        "output": output,
        "unlocked": unlocked,
        "unlock_message": unlock_message
    })


@app.route('/api/state/update', methods=['POST'])
def update_state():
    data = request.json or {}
    state_data = session.get('state', {})
    player_name = state_data.get('player_name', 'Operative')
    state = GameState(player_name)
    state.score = state_data.get('score', 0)
    state.stealth = state_data.get('stealth', 100)
    state.flags = state_data.get('flags', [])

    state.update_score(data.get('score', 0))
    result = state.update_stealth(data.get('stealth', 0))
    if data.get('flag'):
        state.add_flag(data['flag'])

    session['state'] = state.to_dict()
    return jsonify({
        "status": result,
        "score": state.score,
        "stealth": state.stealth,
        "stealth_status": state.get_stealth_status(),
        "flags": state.flags
    })


@app.route('/api/scenarios')
def list_scenarios():
    return jsonify(SCENARIO_LIST)


if __name__ == '__main__':
    print(f"[*] Project root: {PROJECT_ROOT}")
    print("[*] Starting WarGaming server on http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
