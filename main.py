"""
main.py — Entry point for the CrewAI Web Research Assistant.

Usage:
    python main.py

The script prompts for a research topic, runs the crew, prints the brief,
and saves it as a Markdown file in the output/ folder.
"""

import sys
from datetime import datetime
from pathlib import Path

from crew import build_crew

# Avoid UnicodeEncodeError for emoji / special characters on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def sanitize_filename(text: str, max_length: int = 50) -> str:
    """Convert a topic string into a safe filename fragment."""
    safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in text)
    return safe.strip().replace(" ", "_")[:max_length] or "research"


def save_brief(content: str, topic: str) -> Path:
    """Save the research brief to output/<topic>_<timestamp>.md."""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{sanitize_filename(topic)}_{timestamp}.md"
    filepath = output_dir / filename

    filepath.write_text(content, encoding="utf-8")
    return filepath


def main() -> None:
    print("=" * 60)
    print("    🔍  CrewAI Web Research Assistant")
    print("=" * 60)

    # ── Get topic from user ───────────────────────────────────────────────────
    topic = input("\nEnter a research topic: ").strip()
    if not topic:
        print("❌ No topic entered. Exiting.")
        sys.exit(1)

    print(f"\n🚀 Researching: '{topic}'")
    print("   (The agent will run several web searches — this may take 30-60 seconds)\n")
    print("-" * 60)

    # ── Run the crew ──────────────────────────────────────────────────────────
    try:
        crew = build_crew()
        result = crew.kickoff(inputs={"topic": topic})
    except Exception as e:
        print(f"\n❌ Research failed: {e}")
        sys.exit(1)

    # CrewAI returns a CrewOutput object; convert to plain string
    brief = str(result)

    # ── Display result ────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("    📋  RESEARCH BRIEF")
    print("=" * 60 + "\n")
    print(brief)

    # ── Save to file ──────────────────────────────────────────────────────────
    saved_path = save_brief(brief, topic)
    print(f"\n✅ Brief saved to: {saved_path}")


if __name__ == "__main__":
    main()