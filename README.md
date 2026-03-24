# OpenResearch Copilot 🤖📄

A human-in-the-loop research assistant for understanding and reproducing papers in **Computer Vision**, **Computer Graphics**, and **World Models**.

## Features

- 📚 **Paper Loading**: Load papers from arXiv or local PDFs
- 🔍 **Intelligent Analysis**: Extract methodology, experiments, and key contributions
- 🔗 **Code Discovery**: Automatically find associated code repositories
- 📋 **Reproduction Plans**: Generate step-by-step reproduction guides
- 🔎 **Related Papers**: Find and compare similar research
- 💬 **Interactive Chat**: Ask questions about papers
- 🧠 **Memory**: Persistent storage of papers and analyses

## Installation

```bash
# Clone the repository
git clone https://github.com/caimingshuo/OpenResearch-Copilot.git
cd OpenResearch-Copilot

# Install in development mode
pip install -e ".[dev]"

# Or install with all optional dependencies
pip install -e ".[all]"
```

## Quick Start

### 1. Configure

Create a configuration file (optional):

```bash
orc config --init
```

Or set environment variables:

```bash
export OPENAI_API_KEY="your-api-key"
export GITHUB_TOKEN="your-github-token"  # Optional, for higher rate limits
```

### 2. Load and Analyze a Paper

```bash
# Load from arXiv
orc load "https://arxiv.org/abs/2401.12345"

# Or by arXiv ID
orc load "arXiv:2401.12345"

# Analyze the paper
orc analyze "arXiv:2401.12345"
```

### 3. Create a Reproduction Plan

```bash
orc plan "arXiv:2401.12345"
```

### 4. Find Related Papers

```bash
orc related "arXiv:2401.12345" --max-results 20
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `orc load <source>` | Load a paper from arXiv or PDF |
| `orc analyze <source>` | Analyze a paper interactively |
| `orc plan <source>` | Create a reproduction plan |
| `orc related <source>` | Find related papers |
| `orc list-papers` | List papers in memory |
| `orc chat <message>` | Chat about research topics |
| `orc export <paper-id>` | Export analysis to file |
| `orc config` | Show/manage configuration |

## Python API

```python
from src.core.copilot import OpenResearchCopilot

# Initialize
copilot = OpenResearchCopilot()

# Load a paper
paper = copilot.load_paper("https://arxiv.org/abs/2401.12345")

# Analyze
analysis = copilot.analyze(paper, focus=["methodology", "experiments"])

# Create reproduction plan
plan = copilot.plan_reproduction(paper)

# Find related papers
related = copilot.find_related(paper)
```

## Architecture

```
OpenResearch Copilot
├── Core
│   ├── Copilot          # Main interface
│   ├── Models           # Data models (Pydantic)
│   ├── Config           # Configuration management
│   ├── Memory           # Persistent storage
│   └── Workflow         # Human-in-the-loop engine
├── Agents
│   ├── PaperReader      # Paper understanding
│   ├── CodeExplorer     # Repository analysis
│   ├── ExperimentPlanner # Experiment planning
│   └── ReproductionHelper # Reproduction guidance
└── Tools
    ├── ArxivTool        # arXiv integration
    ├── GitHubTool       # GitHub repository access
    └── PapersWithCode   # Papers With Code API
```

## Supported Domains

- **Computer Vision (CV)**: Image classification, detection, segmentation, generation
- **Computer Graphics (CG)**: Rendering, geometry, animation, NeRF, Gaussian Splatting
- **World Models**: Model-based RL, environment simulation, planning

## Configuration

Create a `config.yaml` file:

```yaml
llm:
  provider: openai  # or anthropic, ollama, openrouter
  model: gpt-4
  temperature: 0.7
  max_tokens: 4000

tools:
  arxiv: true
  github: true
  paperswithcode: true
  github_token: your-token  # Optional

reproduction:
  max_compute_hours: 24
  auto_install_deps: false
  sandbox_mode: true
```

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/
ruff check src/

# Type check
mypy src/
```

## Roadmap

- [ ] PDF parsing and full-text extraction
- [ ] Figure and table extraction
- [ ] Multi-modal analysis (images, videos)
- [ ] Integration with more sources (OpenReview, Semantic Scholar)
- [ ] Web UI for easier interaction
- [ ] Automatic code execution in sandboxed environment
- [ ] Result comparison and validation

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

This project is inspired by the need for better tools to understand and reproduce research in visual computing and world modeling.
