# CrewAI Web Research Assistant

A command-line web research assistant built with [CrewAI](https://www.crewai.com/) and [Tavily](https://tavily.com/). The application uses Google Gemini to run a single senior-researcher agent, perform live web searches, synthesize credible findings, and save a structured Markdown brief.

![Example research output](Screenshot/output_result.png)

## Features

- Conducts 2-3 or more web searches for a user-provided topic
- Uses Gemini for structured analysis and synthesis
- Uses Tavily advanced search with up to eight results per search
- Produces a consistent five-section research brief:
  - Overview
  - Key Findings
  - Supporting Facts and Data
  - Sources
  - Conclusion
- Displays the generated brief in the terminal
- Saves timestamped Markdown reports in `output/`
- Rejects empty topics and reports API or execution failures clearly

## How It Works

```text
User topic
    |
    v
main.py
    |
    v
CrewAI sequential crew
    |
    +--> Senior Web Researcher agent
    |       |
    |       +--> Tavily web search tool
    |
    +--> Google Gemini language model
    |
    v
Markdown research brief
    |
    +--> Terminal output
    +--> output/<topic>_<timestamp>.md
```

The crew is defined in `crew.py`. It creates a Gemini-backed agent, connects it to Tavily search, and runs one research task sequentially.

## Requirements

- Windows with PowerShell
- Python 3.10 or later
- A Google Gemini API key
- A Tavily API key

The Python dependencies are listed in `requirements.txt`:

- `crewai[tools,google-genai]>=1.0.0`
- `tavily-python>=0.5.0`
- `python-dotenv>=1.0.0`
- `litellm>=1.50.0`

## Installation

Clone the repository and enter the project directory:

```powershell
git clone https://github.com/armankhan8150/crewai_researcher.git
cd crewai_researcher
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, use Command Prompt:

```cmd
venv\Scripts\activate.bat
```

Install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## API Configuration

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholders:

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

- Obtain a Gemini key from [Google AI Studio](https://aistudio.google.com).
- Obtain a Tavily key from the [Tavily dashboard](https://app.tavily.com).

Do not commit `.env` or share its contents. It is excluded by `.gitignore`.

## Usage

Start the assistant:

```powershell
python main.py
```

Enter a topic when prompted:

```text
Enter a research topic: Large Language Models in Healthcare
```

The agent will search the web, print its reasoning and tool activity, and show the completed research brief. A Markdown copy is also written to `output/`, for example:

```text
output/Large_Language_Models_in_Healthcare_20261201_163910.md
```

The filename is based on the topic, sanitized for Windows compatibility, limited to 50 characters, and suffixed with a `YYYYMMDD_HHMMSS` timestamp.

## Project Structure

```text
crewai_researcher/
|-- crew.py           # Gemini model, Tavily tool, agent, task, and crew
|-- main.py           # Interactive entry point and Markdown file writer
|-- requirements.txt  # Runtime dependencies
|-- .env.example      # Environment variable template
|-- .gitignore        # Excludes secrets, virtual environments, and output
|-- Screenshot/       # Example terminal output
|-- output/           # Generated briefs (created when needed)
`-- venv/             # Local virtual environment
```

## Configuration

The following settings are configured in `crew.py`:

| Setting | Current value | Purpose |
|---|---|---|
| Gemini model | `gemini-3.5-flash-lite` | Generates and structures the research brief |
| Temperature | `0.3` | Keeps responses focused and factual |
| Tavily search depth | `advanced` | Retrieves broader search results |
| Search results | `8` | Maximum results per search operation |
| Agent iterations | `8` | Maximum tool-call rounds |
| Agent request limit | `10 RPM` | Limits requests per minute |
| Process | Sequential | Runs the single task in sequence |

Adjust these values only if the selected Gemini model and your API plan support the requested behavior.

## Troubleshooting

### `GEMINI_API_KEY` or `TAVILY_API_KEY` is missing

Verify that `.env` exists in the project root and contains both variables. Restart the terminal process after changing the file.

### PowerShell cannot activate the virtual environment

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### API or search requests fail

- Confirm that both keys are valid and active.
- Check API quotas and billing status.
- Check network access to Google AI Studio and Tavily.
- Re-run with the terminal visible for the full CrewAI error details.

### The `output/` folder does not appear

It is created automatically after a successful crew execution and when `main.py` saves the result.

## Security and Responsible Use

- Never commit real API keys.
- Keep generated reports and source links separate from secrets.
- Validate factual claims and source URLs before using a report for professional or academic decisions.
- Tavily and Gemini usage may be subject to provider quotas and charges.

## Development Notes

The project has no separate test suite or build step. Changes can be validated with:

```powershell
python -m compileall main.py crew.py
python main.py
```
