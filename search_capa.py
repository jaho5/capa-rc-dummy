#!/usr/bin/env python3
"""
CLI tool for semantic search over CAPA records in ChromaDB.
"""

import sys
import chromadb
from rich.console import Console
from rich.table import Table
from rich.panel import Panel


def search_capa(query: str, n_results: int = 5):
    """Search CAPA records using semantic similarity."""
    console = Console()

    # Connect to ChromaDB
    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        collection = client.get_collection(name="capa_records")
    except Exception as e:
        console.print(f"[red]Error connecting to ChromaDB: {e}[/red]")
        console.print("[yellow]Run 'embed_capa_data.py' first to create the database.[/yellow]")
        sys.exit(1)

    # Perform similarity search
    console.print(f"\n[cyan]Searching for:[/cyan] {query}\n")

    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )

    # Display results
    if not results['ids'][0]:
        console.print("[yellow]No results found.[/yellow]")
        return

    for idx, (doc_id, document, metadata, distance) in enumerate(
        zip(results['ids'][0], results['documents'][0], results['metadatas'][0], results['distances'][0])
    ):
        # Create a table for each result
        table = Table(title=f"Result {idx + 1} - {metadata['capa_id']} (Distance: {distance:.4f})",
                     show_header=False,
                     border_style="cyan")

        table.add_column("Field", style="bold yellow", width=20)
        table.add_column("Value", style="white")

        # Add metadata rows
        table.add_row("CAPA ID", metadata['capa_id'])
        table.add_row("Date Opened", metadata['date_opened'])
        table.add_row("Department", metadata['department'])
        table.add_row("Issue Type", metadata['issue_type'])
        table.add_row("Severity", metadata['severity'])
        table.add_row("Owner", metadata['owner'])
        table.add_row("Status", metadata['status'])

        console.print(table)

        # Print the full document in a panel
        console.print(Panel(document, title="Full Record", border_style="green"))
        console.print()


def main():
    """Main CLI entry point."""
    console = Console()

    # Connect to ChromaDB once at startup
    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        collection = client.get_collection(name="capa_records")
    except Exception as e:
        console.print(f"[red]Error connecting to ChromaDB: {e}[/red]")
        console.print("[yellow]Run 'embed_capa_data.py' first to create the database.[/yellow]")
        sys.exit(1)

    console.print("[bold green]CAPA Search Tool[/bold green]")
    console.print("Type 'quit' or 'exit' to stop\n")

    # Interactive loop
    while True:
        try:
            # Get query from user
            query = console.input("[bold cyan]Search query:[/bold cyan] ").strip()

            if query.lower() in ['quit', 'exit', 'q']:
                console.print("\n[yellow]Goodbye![/yellow]")
                break

            if not query:
                continue

            # Ask for number of results
            n_results_input = console.input("[bold cyan]Number of results (default 5):[/bold cyan] ").strip()
            n_results = 5
            if n_results_input:
                try:
                    n_results = int(n_results_input)
                except ValueError:
                    console.print("[yellow]Invalid number, using default (5)[/yellow]")

            # Perform search
            console.print(f"\n[cyan]Searching for:[/cyan] {query}\n")

            results = collection.query(
                query_texts=[query],
                n_results=n_results
            )

            # Display results
            if not results['ids'][0]:
                console.print("[yellow]No results found.[/yellow]\n")
                continue

            for idx, (doc_id, document, metadata, distance) in enumerate(
                zip(results['ids'][0], results['documents'][0], results['metadatas'][0], results['distances'][0])
            ):
                # Create a table for each result
                table = Table(title=f"Result {idx + 1} - {metadata['capa_id']} (Distance: {distance:.4f})",
                             show_header=False,
                             border_style="cyan")

                table.add_column("Field", style="bold yellow", width=20)
                table.add_column("Value", style="white")

                # Add metadata rows
                table.add_row("CAPA ID", metadata['capa_id'])
                table.add_row("Date Opened", metadata['date_opened'])
                table.add_row("Department", metadata['department'])
                table.add_row("Issue Type", metadata['issue_type'])
                table.add_row("Severity", metadata['severity'])
                table.add_row("Owner", metadata['owner'])
                table.add_row("Status", metadata['status'])

                console.print(table)

                # Print the full document in a panel
                console.print(Panel(document, title="Full Record", border_style="green"))
                console.print()

            console.print("[dim]" + "─" * 80 + "[/dim]\n")

        except KeyboardInterrupt:
            console.print("\n\n[yellow]Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]\n")


if __name__ == "__main__":
    main()
