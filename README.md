# ⚔️ WarGaming — Cybersecurity Story Mode Game

> *Step into the shoes of a hacker. Every choice matters. Every command counts.*

![WarGaming](https://img.shields.io/badge/WarGaming-v1.0-red?style=for-the-badge&logo=hackthebox)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-Web-green?style=for-the-badge&logo=flask)

---

## 🎯 What is WarGaming?

WarGaming is an **immersive cybersecurity story-mode game** that puts you in the middle of real-world hacking scenarios. Make decisions, execute simulated commands, and learn offensive & defensive cyber tactics through engaging narratives.

### 🕹️ Game Modes
- **CLI Mode** — Hacker terminal aesthetic with rich UI
- **Web Mode** — Browser-based with a dark hacker interface

---

## 📖 Scenarios

| # | Scenario | Tactics | Difficulty |
|---|----------|---------|------------|
| 01 | **Operation Phantom Mail** | Social Engineering / Phishing | ⭐⭐ |
| 02 | **Ghost in the Network** | Network Penetration | ⭐⭐⭐ |
| 03 | **Web of Lies** | Web App Attacks (SQLi, XSS) | ⭐⭐⭐ |
| 04 | **Ransomware Rising** | Malware / Ransomware Deployment | ⭐⭐⭐⭐ |
| 05 | **The Flag Hunt** | CTF-style Challenges | ⭐⭐⭐ |
| 06 | **The Mole** | Insider Threat | ⭐⭐⭐⭐⭐ |

---

## 🚀 Quick Start

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Play via CLI
```bash
python cli/main.py
```

### Play via Web
```bash
python web/app.py
# Open http://localhost:5000
```

---

## 🗂️ Project Structure

```
WarGaming/
├── cli/                    # CLI game interface
│   ├── main.py             # Entry point
│   ├── engine.py           # CLI game engine
│   └── renderer.py         # Rich terminal renderer
├── web/                    # Web interface
│   ├── app.py              # Flask backend
│   ├── templates/          # HTML templates
│   └── static/             # CSS, JS assets
├── scenarios/              # All game scenarios
│   ├── s01_phishing/       # Social Engineering
│   ├── s02_network_pentest/# Network Penetration
│   ├── s03_webapp_attacks/ # Web App Attacks
│   ├── s04_malware/        # Malware/Ransomware
│   ├── s05_ctf/            # CTF Challenges
│   └── s06_insider_threat/ # Insider Threat
├── engine/                 # Core game engine
│   ├── game_state.py       # Player state manager
│   ├── scenario_loader.py  # Loads JSON scenarios
│   └── command_simulator.py# Fake terminal commands
└── data/                   # Game data & profiles
```

---

## ⚠️ Disclaimer

This game is for **educational purposes only**. All hacking scenarios are **simulated** and do not involve real attacks. Use the knowledge responsibly.

---

**Built by PM2003 | Root Mafia**
