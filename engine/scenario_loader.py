"""
Scenario Loader — Loads and navigates JSON-based story scenarios.
"""

import json
from pathlib import Path
from typing import Dict, Optional, List


class ScenarioLoader:
    """Loads scenario JSON files and navigates story nodes."""

    SCENARIOS = {
        "s01": "scenarios/s01_phishing/story.json",
        "s02": "scenarios/s02_network_pentest/story.json",
        "s03": "scenarios/s03_webapp_attacks/story.json",
        "s04": "scenarios/s04_malware/story.json",
        "s05": "scenarios/s05_ctf/story.json",
        "s06": "scenarios/s06_insider_threat/story.json"
    }

    def __init__(self):
        self.current_scenario_data = None
        self.current_scenario_id = None

    def load(self, scenario_id: str) -> Dict:
        """Load a scenario by ID."""
        if scenario_id not in self.SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario_id}")

        path = Path(self.SCENARIOS[scenario_id])
        if not path.exists():
            raise FileNotFoundError(f"Scenario file not found: {path}")

        with open(path) as f:
            self.current_scenario_data = json.load(f)

        self.current_scenario_id = scenario_id
        return self.current_scenario_data

    def get_node(self, node_id: str) -> Optional[Dict]:
        """Get a specific story node."""
        if not self.current_scenario_data:
            return None
        return self.current_scenario_data.get('nodes', {}).get(node_id)

    def get_choices(self, node_id: str) -> List[Dict]:
        """Get available choices for a node."""
        node = self.get_node(node_id)
        if not node:
            return []
        return node.get('choices', [])

    def get_metadata(self) -> Dict:
        """Get scenario metadata."""
        if not self.current_scenario_data:
            return {}
        return self.current_scenario_data.get('metadata', {})

    def list_scenarios(self) -> List[Dict]:
        """List all available scenarios with metadata."""
        result = []
        for sid, path in self.SCENARIOS.items():
            try:
                with open(Path(path)) as f:
                    data = json.load(f)
                meta = data.get('metadata', {})
                result.append({"id": sid, **meta})
            except Exception:
                result.append({"id": sid, "title": "Unknown", "difficulty": "?"})
        return result
