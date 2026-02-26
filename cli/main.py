"""
WarGaming CLI — Cybersecurity Story Mode Game
Run: python cli/main.py
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
import pyfiglet

from engine.game_state import GameState
from engine.scenario_loader import ScenarioLoader
from engine.command_simulator import CommandSimulator

console = Console()
loader = ScenarioLoader()
simulator = CommandSimulator()


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def banner():
    clear()
    ascii_art = pyfiglet.figlet_format("WARGAMING", font="doom")
    console.print(f"[bold red]{ascii_art}[/bold red]")
    console.print(Panel(
        "[bold cyan]⚔️  Cybersecurity Story Mode Game[/bold cyan]\n"
        "[dim]By Root Mafia | PM2003[/dim]\n\n"
        "[yellow]⚠️  Educational purposes only. All scenarios are simulated.[/yellow]",
        border_style="red"
    ))


def show_hud(state: GameState):
    table = Table(show_header=False, box=None)
    table.add_column(style="cyan")
    table.add_column(style="white")
    table.add_row("👤 Player", state.player_name)
    table.add_row("⭐ Score", str(state.score))
    table.add_row("🕵️ Stealth", f"{state.stealth}% {state.get_stealth_status()}")
    table.add_row("🛠️ Tools", ', '.join(state.inventory) if state.inventory else 'None')
    table.add_row("🚩 Flags", str(len(state.flags)))
    table.add_row("⏱️ Time", state.get_elapsed_time())
    console.print(Panel(table, title="[bold green][ HUD ][/bold green]", border_style="green"))


def show_scenario_menu():
    console.print("\n[bold cyan]📖 SELECT SCENARIO[/bold cyan]\n")
    scenarios = [
        ("s01", "Operation Phantom Mail", "Social Engineering", "⭐⭐   "),
        ("s02", "Ghost in the Network",   "Network Pentest",    "⭐⭐⭐  "),
        ("s03", "Web of Lies",            "Web App Attacks",    "⭐⭐⭐  "),
        ("s04", "Ransomware Rising",      "Malware/Ransomware", "⭐⭐⭐⭐ "),
        ("s05", "The Flag Hunt",          "CTF Challenges",     "⭐⭐⭐  "),
        ("s06", "The Mole",              "Insider Threat",     "⭐⭐⭐⭐⭐")
    ]
    table = Table(title="Available Scenarios", border_style="cyan")
    table.add_column("#", style="bold yellow", width=4)
    table.add_column("Title", style="bold white")
    table.add_column("Category", style="cyan")
    table.add_column("Difficulty", style="yellow")

    for i, (sid, title, category, diff) in enumerate(scenarios, 1):
        table.add_row(str(i), title, category, diff)

    console.print(table)
    return scenarios


def type_text(text: str, speed: float = 0.02):
    for char in text:
        console.print(char, end='', highlight=False)
        time.sleep(speed)
    console.print()


def run_node(state: GameState, node_id: str):
    node = loader.get_node(node_id)
    if not node:
        console.print("[red]Error: Node not found.[/red]")
        return None

    console.print()
    console.print(Panel(
        f"[bold white]{node.get('story', '')}[/bold white]",
        title=f"[bold cyan][ {node.get('title', '')} ][/bold cyan]",
        border_style="cyan"
    ))

    # Show simulated command if present
    if 'command' in node:
        cmd = node['command']
        console.print(f"\n[bold green]$ {cmd}[/bold green]")
        with Progress(SpinnerColumn(), TextColumn("[cyan]Executing..."), transient=True) as p:
            p.add_task("run", total=None)
            time.sleep(1.5)
        output = simulator.simulate(cmd)
        console.print(Panel(f"[dim green]{output}[/dim green]", border_style="green"))

    # Capture flag if present
    if 'flag' in node:
        flag = node['flag']
        state.add_flag(flag)
        console.print(f"\n[bold yellow]🚩 FLAG CAPTURED: {flag}[/bold yellow]")

    # Check outcome
    outcome = node.get('outcome')
    if outcome == 'complete':
        console.print(f"\n[bold green]{'='*50}[/bold green]")
        console.print(f"[bold green]✅ SCENARIO COMPLETE![/bold green]")
        state.complete_scenario(loader.current_scenario_id)
        return 'complete'
    elif outcome == 'failed':
        console.print(f"\n[bold red]❌ Mission Failed — Retry?[/bold red]")
        return 'failed'

    choices = node.get('choices', [])
    if not choices:
        return 'complete'

    console.print("\n[bold yellow]What do you do?[/bold yellow]")
    for i, choice in enumerate(choices, 1):
        console.print(f"  [bold cyan][{i}][/bold cyan] {choice['text']}")

    while True:
        try:
            choice_num = IntPrompt.ask("\n[bold]Your choice[/bold]", default=1)
            if 1 <= choice_num <= len(choices):
                chosen = choices[choice_num - 1]
                state.update_score(chosen.get('score', 0))
                status = state.update_stealth(chosen.get('stealth', 0))
                state.record_choice(loader.current_scenario_id, node_id, chosen['text'])
                if status == 'DETECTED':
                    console.print("\n[bold red]🚨 YOU HAVE BEEN DETECTED! Game over.[/bold red]")
                    return 'detected'
                return chosen['next']
            else:
                console.print("[red]Invalid choice.[/red]")
        except (ValueError, KeyboardInterrupt):
            console.print("[red]Invalid input.[/red]")


def play_scenario(state: GameState, scenario_id: str):
    try:
        loader.load(scenario_id)
    except FileNotFoundError as e:
        console.print(f"[red]Error: {e}[/red]")
        return

    meta = loader.get_metadata()
    console.print(Panel(
        f"[bold white]{meta.get('description', '')}[/bold white]\n\n"
        f"[cyan]Tactics:[/cyan] {', '.join(meta.get('tactics', []))}\n"
        f"[yellow]Difficulty:[/yellow] {meta.get('difficulty', '?')} {'⭐' * meta.get('difficulty_stars', 1)}\n"
        f"[green]Est. Time:[/green] {meta.get('estimated_time', '?')}",
        title=f"[bold red][ {meta.get('title', 'Scenario')} ][/bold red]",
        border_style="red"
    ))

    Prompt.ask("\n[dim]Press Enter to begin[/dim]")

    current_node = 'start'
    while current_node not in ('complete', 'failed', 'detected', None):
        show_hud(state)
        current_node = run_node(state, current_node)

    show_hud(state)
    state.save()
    console.print("\n[dim]Progress saved.[/dim]")


def main():
    banner()
    player_name = Prompt.ask("\n[bold cyan]Enter your hacker alias[/bold cyan]")

    # Try to load existing save
    state = GameState.load(player_name) or GameState(player_name)
    console.print(f"\n[green]Welcome back, {player_name}![/green]" if state.score > 0 else f"\n[cyan]New profile created: {player_name}[/cyan]")

    while True:
        console.print("\n[bold cyan]MAIN MENU[/bold cyan]")
        console.print("[1] 🎮 Play Scenario")
        console.print("[2] 📊 View Stats")
        console.print("[3] 🚩 View Captured Flags")
        console.print("[4] ❌ Quit")

        choice = Prompt.ask("\nSelect", choices=['1', '2', '3', '4'], default='1')

        if choice == '1':
            scenarios = show_scenario_menu()
            sc_num = IntPrompt.ask("\nSelect scenario (1-6)", default=1)
            if 1 <= sc_num <= len(scenarios):
                play_scenario(state, scenarios[sc_num - 1][0])

        elif choice == '2':
            show_hud(state)
            completed = state.completed_scenarios
            console.print(f"\n[cyan]Completed scenarios:[/cyan] {', '.join(completed) if completed else 'None'}")

        elif choice == '3':
            if state.flags:
                for f in state.flags:
                    console.print(f"[yellow]🚩 {f}[/yellow]")
            else:
                console.print("[dim]No flags captured yet.[/dim]")

        elif choice == '4':
            state.save()
            console.print("\n[red]Stay in the shadows. — WarGaming[/red]")
            sys.exit(0)


if __name__ == "__main__":
    main()
