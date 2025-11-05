#!/usr/bin/env python3
"""
Display statistics about the CAPA ChromaDB database.
"""

import chromadb
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import sys


def main():
    """Display database statistics."""
    console = Console()

    # Connect to ChromaDB
    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        collection = client.get_collection(name="capa_records")
    except Exception as e:
        console.print(f"[red]Error connecting to ChromaDB: {e}[/red]")
        console.print("[yellow]Run 'embed_capa_data.py' first to create the database.[/yellow]")
        sys.exit(1)

    # Get basic stats
    total_records = collection.count()

    # Get all records to analyze metadata
    results = collection.get()

    # Analyze metadata
    departments = {}
    issue_types = {}
    severities = {}
    statuses = {}

    for metadata in results['metadatas']:
        # Count departments
        dept = metadata.get('department', 'Unknown')
        departments[dept] = departments.get(dept, 0) + 1

        # Count issue types
        issue = metadata.get('issue_type', 'Unknown')
        issue_types[issue] = issue_types.get(issue, 0) + 1

        # Count severities
        severity = metadata.get('severity', 'Unknown')
        severities[severity] = severities.get(severity, 0) + 1

        # Count statuses
        status = metadata.get('status', 'Unknown')
        statuses[status] = statuses.get(status, 0) + 1

    # Display summary
    console.print(Panel(
        f"[bold cyan]Total CAPA Records:[/bold cyan] {total_records}",
        title="[bold green]CAPA Database Statistics[/bold green]",
        border_style="green"
    ))

    # Department breakdown
    dept_table = Table(title="Records by Department", border_style="cyan")
    dept_table.add_column("Department", style="yellow", no_wrap=True)
    dept_table.add_column("Count", justify="right", style="green")
    dept_table.add_column("Percentage", justify="right", style="blue")

    for dept, count in sorted(departments.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_records) * 100
        dept_table.add_row(dept, str(count), f"{percentage:.1f}%")

    console.print(dept_table)

    # Issue type breakdown
    issue_table = Table(title="Records by Issue Type", border_style="cyan")
    issue_table.add_column("Issue Type", style="yellow", no_wrap=True)
    issue_table.add_column("Count", justify="right", style="green")
    issue_table.add_column("Percentage", justify="right", style="blue")

    for issue, count in sorted(issue_types.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_records) * 100
        issue_table.add_row(issue, str(count), f"{percentage:.1f}%")

    console.print(issue_table)

    # Severity breakdown
    severity_table = Table(title="Records by Severity", border_style="cyan")
    severity_table.add_column("Severity", style="yellow", no_wrap=True)
    severity_table.add_column("Count", justify="right", style="green")
    severity_table.add_column("Percentage", justify="right", style="blue")

    severity_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
    sorted_severities = sorted(severities.items(),
                               key=lambda x: severity_order.get(x[0], 999))

    for severity, count in sorted_severities:
        percentage = (count / total_records) * 100
        severity_table.add_row(severity, str(count), f"{percentage:.1f}%")

    console.print(severity_table)

    # Status breakdown
    status_table = Table(title="Records by Status", border_style="cyan")
    status_table.add_column("Status", style="yellow", no_wrap=True)
    status_table.add_column("Count", justify="right", style="green")
    status_table.add_column("Percentage", justify="right", style="blue")

    for status, count in sorted(statuses.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_records) * 100
        status_table.add_row(status, str(count), f"{percentage:.1f}%")

    console.print(status_table)


if __name__ == "__main__":
    main()
