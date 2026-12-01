"""
crew.py — Defines the agent, task, and crew for the Web Research Assistant.

Architecture:
  Agent  : Senior Web Researcher  (uses TavilySearchTool for live web search)
  Task   : Research a topic and return a structured markdown brief
  Crew   : Runs the single agent -> single task pipeline sequentially
  LLM    : Google Gemini 2.5 Flash (fast, good tool use, generous free tier)
"""

import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai_tools import TavilySearchTool
from dotenv import load_dotenv

load_dotenv()


def build_crew() -> Crew:
    """Construct and return the research crew."""

    # ── LLM ──────────────────────────────────────────────────────────────────
    # The "gemini/" prefix tells CrewAI to route the call to Google's Gemini API.
    # Requires GEMINI_API_KEY in .env (get one at https://aistudio.google.com).
    llm = LLM(
        model="gemini-3.5-flash-lite",
        api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.3,
    )

    # ── Tool ─────────────────────────────────────────────────────────────────
    # TavilySearchTool wraps the Tavily API — a search engine built for AI.
    # It returns clean, structured results (title, URL, content snippet).
    # Requires TAVILY_API_KEY in .env (free tier: 1,000 searches/month).
    # Get your key at: https://app.tavily.com
    search_tool = TavilySearchTool(
        search_depth="advanced",
        max_results=8,
    )

    # ── Agent ─────────────────────────────────────────────────────────────────
    # The agent's role, goal, and backstory shape how the LLM behaves.
    # Think of them as a detailed system prompt that CrewAI injects automatically.
    researcher = Agent(
        role="Senior Web Researcher",
        goal=(
            "Research the topic '{topic}' thoroughly using web search. "
            "Find accurate, current information from reliable sources and "
            "compile it into a clear, well-structured research brief."
        ),
        backstory=(
            "You are an expert researcher with ten years of experience tracking "
            "down credible information across the web. You are meticulous about "
            "citing real source URLs, distinguishing facts from opinion, and "
            "presenting findings in a clean, scannable format. You never invent "
            "statistics — if you cannot find a number, you say so."
        ),
        tools=[search_tool],
        llm=llm,
        verbose=True,            # Print agent thinking to terminal
        allow_delegation=False,  # Single agent — no delegation needed
        max_iter=8,              # Max tool-call rounds before forced finish
        max_rpm=10,              # Stay under Gemini free-tier rate limits
    )

    # ── Task ──────────────────────────────────────────────────────────────────
    # description     -> what the agent must do (injected into its prompt)
    # expected_output -> the exact format we want back
    # {topic} is a placeholder filled at kickoff() time
    research_task = Task(
        description=(
            "Research the following topic using the web search tool: **{topic}**\n\n"
            "Instructions:\n"
            "1. Run at least 2-3 different search queries to gather comprehensive data.\n"
            "2. Read the results carefully and extract only accurate, verifiable information.\n"
            "3. Never invent statistics, quotes, or URLs — use only what you found.\n\n"
            "Your final output must contain ALL five sections listed below."
        ),
        expected_output=(
            "A research brief in Markdown format with exactly these five sections:\n\n"
            "# [Topic Title]\n\n"
            "## Overview\n"
            "A 2-3 sentence plain-language summary of what this topic is and why it matters.\n\n"
            "## Key Findings\n"
            "- [5 to 7 bullet points, each one concise and factual]\n\n"
            "## Supporting Facts & Data\n"
            "Specific numbers, statistics, dates, or measurements found in the sources.\n\n"
            "## Sources\n"
            "- [At least 3 real URLs used to gather the above information]\n\n"
            "## Conclusion\n"
            "A 2-3 sentence wrap-up covering the significance or outlook of the topic."
        ),
        agent=researcher,
    )

    # ── Crew ──────────────────────────────────────────────────────────────────
    # Process.sequential = tasks run one after another (only one task here).
    return Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
        verbose=True,
    )