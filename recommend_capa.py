#!/usr/bin/env python3
"""
CAPA Recommendation System using RAG (Retrieval Augmented Generation).

This script:
1. Takes a new CAPA description/root cause as input
2. Retrieves similar historical CAPAs from ChromaDB
3. Uses Anthropic's Claude API to generate recommendations for CAPA fields
"""

import os
import sys
import chromadb
from anthropic import Anthropic
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class CAPARecommendationSystem:
    """RAG-based CAPA recommendation system."""

    def __init__(self, chroma_path: str = "./chroma_db"):
        """Initialize the recommendation system."""
        self.console = Console()

        # Initialize ChromaDB
        try:
            self.client = chromadb.PersistentClient(path=chroma_path)
            self.collection = self.client.get_collection(name="capa_records")
        except Exception as e:
            self.console.print(f"[red]Error connecting to ChromaDB: {e}[/red]")
            self.console.print("[yellow]Run 'embed_capa_data.py' first to create the database.[/yellow]")
            sys.exit(1)

        # Initialize Anthropic API
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            self.console.print("[red]Error: ANTHROPIC_API_KEY environment variable not set[/red]")
            self.console.print("[yellow]Add to .env file: ANTHROPIC_API_KEY=your-key-here[/yellow]")
            sys.exit(1)

        self.anthropic = Anthropic(api_key=api_key)

    def retrieve_similar_capas(self, description: str, n_results: int = 5):
        """Retrieve similar CAPAs from ChromaDB."""
        results = self.collection.query(
            query_texts=[description],
            n_results=n_results
        )
        return results

    def format_context(self, results):
        """Format retrieved CAPAs as context for the LLM."""
        if not results['ids'][0]:
            return "No similar historical CAPAs found."

        context = "# Similar Historical CAPAs\n\n"

        for idx, (metadata, document, distance) in enumerate(
            zip(results['metadatas'][0], results['documents'][0], results['distances'][0]), 1
        ):
            context += f"## Historical CAPA {idx} (Similarity Score: {1 - distance:.2f})\n\n"
            context += f"**CAPA ID:** {metadata['capa_id']}\n"
            context += f"**Department:** {metadata['department']}\n"
            context += f"**Issue Type:** {metadata['issue_type']}\n"
            context += f"**Severity:** {metadata['severity']}\n"
            context += f"**Status:** {metadata['status']}\n\n"
            context += f"**Full Record:**\n```\n{document}\n```\n\n"
            context += "---\n\n"

        return context

    def generate_recommendations(self, new_description: str, context: str):
        """Use Claude to generate CAPA field recommendations."""

        prompt = f"""You are a CAPA (Corrective and Preventive Action) management expert.

A new CAPA has been opened with the following description:

**New CAPA Description/Root Cause:**
{new_description}

Below are similar historical CAPAs from our database that can provide guidance:

{context}

Based on the new CAPA description and the historical similar CAPAs, provide recommendations in TWO SECTIONS:

## SECTION 1: RECOMMENDATIONS TO USE
This section contains brief, verifiable content that users will copy into the CAPA form. Keep it concise.

**Department:** [Single department name]

**Issue Type:** [Single classification: Nonconformance, Customer Complaint, Internal Audit Finding, etc.]

**Severity:** [Critical / High / Medium / Low]

**Root Cause:**
- [One clear root cause statement, 1-2 sentences max]

**Corrective Action:**
- [Bullet point 1: specific immediate action]
- [Bullet point 2: specific immediate action]
- [Max 3-4 bullets, each under 15 words]

**Preventive Action:**
- [Bullet point 1: specific long-term action]
- [Bullet point 2: specific long-term action]
- [Max 3-4 bullets, each under 15 words]

**Recommended Owner:** [Name or role from historical CAPAs]

## SECTION 2: ANALYSIS & REASONING (Context Only)
This section explains WHY you made these recommendations. Users should read but NOT copy this.

- Brief explanation of which historical CAPAs were most relevant
- Key patterns observed
- Any additional context or considerations

Keep Section 1 SHORT and VERIFIABLE. Keep Section 2 brief (3-5 sentences max)."""

        message = self.anthropic.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return message.content[0].text

    def display_recommendations(self, recommendations: str, similar_capas):
        """Display the recommendations in a formatted way."""
        self.console.print("\n")
        self.console.print(Panel(
            Markdown(recommendations),
            title="[bold green]AI-Powered CAPA Recommendations[/bold green]",
            border_style="green",
            padding=(1, 2)
        ))

        # Display the similar CAPAs that were used
        self.console.print("\n[bold cyan]Based on these similar historical CAPAs:[/bold cyan]\n")

        if similar_capas['ids'][0]:
            for idx, (metadata, distance) in enumerate(
                zip(similar_capas['metadatas'][0], similar_capas['distances'][0]), 1
            ):
                table = Table(
                    title=f"Historical CAPA {idx}: {metadata['capa_id']} (Similarity: {1-distance:.2f})",
                    show_header=False,
                    border_style="dim"
                )
                table.add_column("Field", style="dim")
                table.add_column("Value")

                table.add_row("Department", metadata['department'])
                table.add_row("Issue Type", metadata['issue_type'])
                table.add_row("Severity", metadata['severity'])
                table.add_row("Status", metadata['status'])

                self.console.print(table)

    def run_interactive(self):
        """Run the recommendation system in interactive mode."""
        self.console.print("[bold green]CAPA Recommendation System[/bold green]")
        self.console.print("Using RAG (Retrieval Augmented Generation) with ChromaDB + Claude\n")
        self.console.print("Type 'quit' or 'exit' to stop\n")

        while True:
            try:
                # Get new CAPA description
                self.console.print("[bold cyan]Enter the new CAPA description/root cause:[/bold cyan]")
                self.console.print("[dim](Press Enter twice when finished)[/dim]")

                lines = []
                while True:
                    line = input()
                    if line.strip().lower() in ['quit', 'exit', 'q']:
                        self.console.print("\n[yellow]Goodbye![/yellow]")
                        return
                    if line == "" and len(lines) > 0:
                        break
                    if line != "":
                        lines.append(line)

                new_description = "\n".join(lines)

                if not new_description.strip():
                    continue

                # Retrieve similar CAPAs
                self.console.print("\n[cyan]Searching for similar historical CAPAs...[/cyan]")
                similar_capas = self.retrieve_similar_capas(new_description, n_results=5)

                # Format context
                context = self.format_context(similar_capas)

                # Generate recommendations using Claude
                self.console.print("[cyan]Generating recommendations with Claude...[/cyan]\n")
                recommendations = self.generate_recommendations(new_description, context)

                # Display results
                self.display_recommendations(recommendations, similar_capas)

                self.console.print("\n[dim]" + "─" * 80 + "[/dim]\n")

            except KeyboardInterrupt:
                self.console.print("\n\n[yellow]Goodbye![/yellow]")
                break
            except Exception as e:
                self.console.print(f"[red]Error: {e}[/red]\n")


def main():
    """Main entry point."""
    system = CAPARecommendationSystem()
    system.run_interactive()


if __name__ == "__main__":
    main()
