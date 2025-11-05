#!/usr/bin/env python3
"""
CAPA RAG System - Main CLI Hub

This system provides AI-powered CAPA management using:
- ChromaDB for vector storage
- Anthropic Claude for recommendations
- Rich terminal UI
"""

import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel


def print_menu():
    """Display the main menu."""
    console = Console()

    console.print("\n")
    console.print(Panel(
        "[bold cyan]CAPA RAG System[/bold cyan]\n"
        "AI-Powered CAPA Management with ChromaDB + Claude",
        border_style="green"
    ))

    table = Table(title="Available Commands", border_style="cyan")
    table.add_column("Command", style="yellow", no_wrap=True)
    table.add_column("Description", style="white")

    table.add_row("uv run python embed_capa_data.py", "Embed CAPA data from Excel into ChromaDB")
    table.add_row("uv run python search_capa.py", "Interactive semantic search over CAPAs")
    table.add_row("uv run python recommend_capa.py", "Get AI recommendations for new CAPAs")
    table.add_row("uv run python db_stats.py", "View database statistics and analytics")

    console.print(table)

    console.print("\n[bold green]Quick Start:[/bold green]")
    console.print("1. Run [cyan]embed_capa_data.py[/cyan] to load your Excel data")
    console.print("2. Use [cyan]search_capa.py[/cyan] to search existing CAPAs")
    console.print("3. Use [cyan]recommend_capa.py[/cyan] to get AI-powered recommendations\n")


def main():
    """Main entry point."""
    print_menu()


if __name__ == "__main__":
    main()
