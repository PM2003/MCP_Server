"""
Game State Manager — Tracks player progress, score, and choices.
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional


class GameState:
    """Manages the player's current game state."""

    def __init__(self, player_name: str):
        self.player_name = player_name
        self.current_scenario = None
        self.current_node = "start"
        self.score = 0
        self.stealth = 100       # 0 = detected, 100 = fully stealthy
        self.skills = {
            "social_engineering": 0,
            "network": 0,
            "web_exploitation": 0,
            "malware": 0,
            "ctf": 0,
            "insider": 0
        }
        self.inventory = []      # Tools collected
        self.flags = []          # CTF flags found
        self.choices_made = []   # History of choices
        self.completed_scenarios = []
        self.start_time = time.time()
        self.achievements = []

    def update_score(self, points: int):
        """Add or subtract score points."""
        self.score = max(0, self.score + points)

    def update_stealth(self, delta: int):
        """Modify stealth level."""
        self.stealth = max(0, min(100, self.stealth + delta))
        if self.stealth == 0:
            return "DETECTED"
        return "OK"

    def add_tool(self, tool: str):
        """Add a tool to inventory."""
        if tool not in self.inventory:
            self.inventory.append(tool)

    def add_flag(self, flag: str):
        """Capture a CTF flag."""
        if flag not in self.flags:
            self.flags.append(flag)
            self.update_score(500)

    def record_choice(self, scenario: str, node: str, choice: str):
        """Record a player choice."""
        self.choices_made.append({
            "scenario": scenario,
            "node": node,
            "choice": choice,
            "timestamp": time.time()
        })

    def complete_scenario(self, scenario_id: str, bonus_score: int = 0):
        """Mark a scenario as completed."""
        if scenario_id not in self.completed_scenarios:
            self.completed_scenarios.append(scenario_id)
            self.update_score(1000 + bonus_score)
            skill_map = {
                "s01_phishing": "social_engineering",
                "s02_network_pentest": "network",
                "s03_webapp_attacks": "web_exploitation",
                "s04_malware": "malware",
                "s05_ctf": "ctf",
                "s06_insider_threat": "insider"
            }
            if scenario_id in skill_map:
                self.skills[skill_map[scenario_id]] += 1

    def get_stealth_status(self) -> str:
        """Get stealth status label."""
        if self.stealth >= 80:
            return "👻 Ghost"
        elif self.stealth >= 60:
            return "🟢 Low Profile"
        elif self.stealth >= 40:
            return "🟡 Suspicious"
        elif self.stealth >= 20:
            return "🟠 Hot"
        else:
            return "🔴 BURNED"

    def get_elapsed_time(self) -> str:
        """Get elapsed game time."""
        elapsed = int(time.time() - self.start_time)
        return f"{elapsed // 60}m {elapsed % 60}s"

    def to_dict(self) -> Dict:
        """Serialize state to dictionary."""
        return {
            "player_name": self.player_name,
            "score": self.score,
            "stealth": self.stealth,
            "skills": self.skills,
            "inventory": self.inventory,
            "flags": self.flags,
            "completed_scenarios": self.completed_scenarios,
            "achievements": self.achievements
        }

    def save(self, path: str = "data/saves"):
        """Save game state to file."""
        save_dir = Path(path)
        save_dir.mkdir(parents=True, exist_ok=True)
        save_path = save_dir / f"{self.player_name}.json"
        with open(save_path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
        return str(save_path)

    @classmethod
    def load(cls, player_name: str, path: str = "data/saves") -> Optional['GameState']:
        """Load game state from file."""
        save_path = Path(path) / f"{player_name}.json"
        if not save_path.exists():
            return None
        with open(save_path) as f:
            data = json.load(f)
        state = cls(player_name)
        state.score = data.get('score', 0)
        state.stealth = data.get('stealth', 100)
        state.skills = data.get('skills', state.skills)
        state.inventory = data.get('inventory', [])
        state.flags = data.get('flags', [])
        state.completed_scenarios = data.get('completed_scenarios', [])
        return state
