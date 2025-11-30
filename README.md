# Azure Functions Content Generation Orchestration Tutorial

## Purpose

This tutorial demonstrates building a **Durable Functions orchestration** using Azure Functions in Python. The project implements a content generation workflow that:

1. **Generates a draft** - Creates initial markdown content for a given topic
2. **Improves the draft** - Enhances the draft with professional structure, additional sections, and summaries
3. **Returns results** - Provides both draft and improved versions via HTTP API

The orchestration uses a **mock OpenAI client** for deterministic, reproducible results without requiring API keys or external services. This makes it ideal for learning, testing, and demonstration purposes.

## Real-World Use Case: Automation Pipeline

This pattern is commonly used in **automation pipelines** where:

### Problem
- Content creation is time-consuming and manual
- Multiple review/refinement steps are needed
- Results should be reproducible and trackable
- Need to integrate with CI/CD pipelines

### Solution Architecture

```
GitHub Push / Manual Trigger
    ↓
[Azure Pipeline / Workflow] 
    ↓
[HTTP POST to /api/orchestrate]
    ├─ Topic: "Feature Documentation"
    ├─ Tone: "technical"
    └─ Audience: "developers"
    ↓
[Orchestration Workflow]
    ├─ Activity 1: Generate Draft
    │  └─ Creates initial markdown outline
    ├─ Activity 2: Improve Draft
    │  └─ Adds sections, examples, formatting
    └─ Returns complete documentation
    ↓
[Write to Repository]
    ├─ Commit improved markdown to docs/
    ├─ Create PR for review
    └─ Auto-merge if approved
    ↓
[Publish Documentation]
    └─ Deploy to documentation website
```

### Practical Example: Automated Documentation Generator

**Scenario:** Generate feature documentation automatically when a new feature branch is created

```bash
# 1. Setup directories via script (setup.py)
# Creates: shared/, tests/, orchestrations/activities/, .vscode/

# 2. Create configuration files via script (setup-files.py)
# Generates: function_app.py, host.json, local.settings.json

# 3. Trigger orchestration via CI/CD
POST /api/orchestrate
{
  "topic": "New Authentication Feature",
  "tone": "technical",
  "audience": "developers"
}

# 4. Response contains:
# - Draft documentation
# - Improved documentation with:
#   * Executive Summary
#   * Core Concepts sections
#   * Practical Applications
#   * Best Practices
#   * Resources

# 5. Automated pipeline:
# - Commits documentation to docs/features/authentication.md
# - Creates pull request for review
# - Notifications sent to team
```

### Benefits in Automation Pipeline

1. **Reproducibility** - Same inputs always produce same outputs (deterministic mock)
2. **Consistency** - Structured format across all generated documentation
3. **Speed** - Generate complete documentation in seconds vs hours
4. **Scalability** - Process multiple topics in parallel
5. **Auditability** - Track what was generated and when
6. **Integration** - Easy to call from CI/CD systems via HTTP

### Example CI/CD Pipeline (Azure DevOps)

```yaml
trigger:
  branches:
    include:
    - feature/*

pool:
  vmImage: 'ubuntu-latest'

steps:
- task: UsePythonVersion@0
  inputs:
    versionSpec: '3.12'

- script: |
    pip install -r requirements.txt
  displayName: 'Install dependencies'

- script: |
    curl -X POST http://orchestration-host:7071/api/orchestrate \
      -H "Content-Type: application/json" \
      -d '{
        "topic": "$(System.PullRequest.SourceBranch)",
        "tone": "technical",
        "audience": "developers"
      }' > docs/feature-$(Build.BuildId).md
  displayName: 'Generate documentation'

- task: Git@1
  inputs:
    repositoryUrl: '$(System.CollectionUri)$(System.TeamProject)/_git/$(Build.Repository.Name)'
    command: 'commit'
    changes: 'docs/feature-$(Build.BuildId).md'
    commitMessage: 'Auto-generate feature documentation'

- task: GitPullRequest@0
  inputs:
    repositoryName: '$(Build.Repository.Name)'
    pullRequestTitle: 'Auto-generated docs for $(System.PullRequest.SourceBranch)'
```

## Agentic AI Pipeline Integration

This project demonstrates **infrastructure-as-code patterns** that are essential for autonomous AI agents working in pipelines:

### Why Setup Files Matter for Agentic AI

Setup Python files (`setup.py` and `setup-files.py`) enable AI agents to:

#### 1. **Self-Provision Environments**
```python
# Instead of manual setup, agents run:
agent.execute("python setup.py")
# Automatically creates:
# ✓ Virtual environment
# ✓ Dependencies installed
# ✓ Directory structure ready
# ✓ Config files generated
```

#### 2. **Multi-Agent Coordination**
```
Agent A (Data Handler)     Agent B (ML Model)      Agent C (API)
     ↓                           ↓                        ↓
setup.py creates          setup.py uses same       setup.py creates
shared/mock_client.py     mock_client.py          function_app.py
     ↓                           ↓                        ↓
All agents work with consistent, compatible dependencies
```

#### 3. **Reproducible Experimentation**
```python
# Agents can run multiple experiments with guaranteed reproducibility
for i in range(10):
    # Each agent run gets identical environment
    setup_environment()
    test_approach_i()
    compare_results()
    cleanup()
```

#### 4. **Self-Healing Pipelines**
```python
class AIAgent:
    def check_and_repair(self):
        if not os.path.exists(".venv"):
            self.execute("python setup.py")  # Auto-repair
        
        try:
            import required_module
        except ImportError:
            self.execute("pip install -r requirements.txt")  # Auto-heal
```

#### 5. **Parallel Agent Workflows**
```
Agent 1 (Experiment)     Agent 2 (Production)     Agent 3 (Testing)
setup.py → .venv1/       setup.py → .venv2/      setup.py → .venv3/
(loose constraints)      (locked versions)       (comprehensive tests)
(fast iteration)         (stability)             (quality assurance)
```

#### 6. **Cost Optimization**
```python
# setup.py creates minimal, efficient environments
# Benefits:
# ✓ Smaller container images
# ✓ Faster startup times
# ✓ Lower cloud costs per agent run
# ✓ Better resource utilization
```

#### 7. **Version Control & Automation**
```python
# Agents can safely manage repositories
setup_project()              # Setup environment
generate_content()           # Agent does work
run_tests()                  # Validate
git_commit("Agent-generated: feature X")  # Track changes
git_push()                   # Deploy
```

### Real-World Agentic AI Example

```python
from shared.mock_openai_client import MockOpenAIClient

class DocumentationAgent:
    """Autonomous agent for documentation generation"""
    
    def __init__(self):
        # Self-provision environment
        self.setup_project()
        self.client = MockOpenAIClient()
    
    def setup_project(self):
        """Agent sets up its own environment"""
        subprocess.run("python setup.py")
        subprocess.run("python setup-files.py")
    
    def generate_docs(self, topics):
        """Agent generates documentation for multiple topics"""
        results = []
        for topic in topics:
            # Use orchestration endpoint
            response = self.post_to_orchestrate({
                "topic": topic,
                "tone": "professional",
                "audience": "developers"
            })
            results.append(response)
        return results
    
    def quality_check(self, results):
        """Agent validates its own work"""
        subprocess.run("python run-tests.py")
        return self.all_tests_passed()
    
    def commit_results(self, results):
        """Agent manages version control"""
        subprocess.run("git add docs/")
        subprocess.run("git commit -m 'Agent-generated documentation'")
        subprocess.run("git push origin main")
```

### Key Benefits for Agentic Pipelines

| Use Case | Benefit |
|----------|---------|
| **Multi-agent coordination** | All agents use compatible versions |
| **Self-healing** | Agents detect and fix environment issues autonomously |
| **Scalability** | Spin up isolated environments per agent task |
| **Reproducibility** | Results consistent across agent runs |
| **Cost efficiency** | Minimal environments = lower cloud costs |
| **Auditability** | Setup files document what was provisioned |
| **CI/CD integration** | Agents can trigger full pipelines |
| **Version management** | Lock dependencies for stable behavior |

### Workflow Example: Multi-Agent Content Pipeline

```
User Request: "Create 10 topic guides"
    ↓
[Orchestration Agent]
    ├─ Runs: python setup.py
    ├─ Runs: python setup-files.py
    └─ Initializes 10 parallel sub-agents
    ↓
[10 Parallel Agents]
    ├─ Agent 1: Topic "Python" → /api/orchestrate
    ├─ Agent 2: Topic "Kubernetes" → /api/orchestrate
    ├─ Agent 3: Topic "TypeScript" → /api/orchestrate
    └─ ... (7 more agents in parallel)
    ↓
[Quality Gate Agent]
    ├─ Runs: python run-tests.py
    ├─ Validates: All outputs pass quality checks
    └─ Approves: Ready for deployment
    ↓
[Deployment Agent]
    ├─ Commits all generated docs
    ├─ Creates PRs for review
    ├─ Merges to main
    └─ Triggers documentation build
    ↓
Complete: 10 professional guides deployed
```

This demonstrates how setup files transform into **autonomous infrastructure management** for AI agents, enabling them to operate independently while maintaining consistency, quality, and auditability.



## Project Structure

```
tutorials/
├── function_app.py                      # Azure Functions entry point with HTTP routes
├── setup-files.py                       # Creates configuration and Python files
├── setup.py                             # Sets up virtual environment and dependencies
├── requirements.txt                     # Python dependencies
├── pytest.ini                           # Test configuration
│
├── orchestrations/                      # Durable Functions orchestration
│   ├── orchestrator.py                  # Main orchestration logic
│   └── activities/
│       └── __init__.py                  # Activity implementations
│
├── shared/
│   └── mock_openai_client.py            # Mock OpenAI client for deterministic responses
│
├── tests/
│   ├── test_generate_content_function.py
│   └── test_orchestration_smoke.py
│
└── .vscode/                             # VS Code configuration
    ├── settings.json
    ├── launch.json
    ├── tasks.json
    └── extensions.json
```

## Quick Start

### 1. Setup Project

```bash
# Create virtual environment and install dependencies
python setup.py

# Create configuration files
python setup-files.py
```

### 2. Run Tests

```bash
python run-tests.py
```

### 3. Start Local Function Host

```bash
# Activate virtual environment
.venv\Scripts\activate

# Start the Functions runtime
func host start
```

The Functions host will start on `http://localhost:7071`

### 4. Test the Orchestration Endpoint

Send a POST request to `/api/orchestrate` with a JSON payload:

```bash
curl -X POST http://localhost:7071/api/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Machine Learning",
    "tone": "professional",
    "audience": "developers"
  }'
```

## Orchestration Architecture

### Overview

The orchestration workflow consists of three components:

1. **HTTP Trigger** (`POST /api/orchestrate`)
   - Receives user input (topic, tone, audience)
   - Validates the topic parameter
   - Initiates the orchestration

2. **Orchestrator Function** (`orchestrator_function_sync`)
   - Coordinates the workflow
   - Calls activities in sequence
   - Returns combined results

3. **Activities**
   - `generate_draft_activity` - Generates initial draft content
   - `improve_draft_activity` - Enhances and refines the draft

### Data Flow

```
HTTP Request
    ↓
[POST /api/orchestrate] → Validate input
    ↓
[Orchestrator] → orchestrator_function_sync(input_data, mock_client)
    ↓
[Activity 1] → generate_draft_activity(topic, tone, audience)
    ↓
[Mock OpenAI Client] → generate_draft() → Returns { markdown: "..." }
    ↓
[Activity 2] → improve_draft_activity(draft_markdown, topic, tone, audience)
    ↓
[Mock OpenAI Client] → improve_draft() → Returns { markdown: "...", summary: "..." }
    ↓
[Orchestrator] → Combine results
    ↓
HTTP Response (200 JSON)
```

## Activities Description

### Activity 1: `generate_draft_activity`

**Purpose:** Generate initial markdown content for a topic

**Input:**
```python
topic: str              # The topic to generate content about
tone: str              # Content tone (default: "neutral")
audience: str          # Target audience (default: "general")
```

**Output:**
```python
{
    "markdown": str    # Raw markdown content
}
```

**Example:**
```python
result = generate_draft_activity(
    topic="Python",
    tone="friendly",
    audience="beginners"
)
# Returns:
# {
#   "markdown": "# Python\n\n## Overview\n..."
# }
```

### Activity 2: `improve_draft_activity`

**Purpose:** Enhance and refine the draft with professional structure

**Input:**
```python
draft_markdown: str     # The original draft content
topic: str             # The topic being improved
tone: str              # Content tone (default: "neutral")
audience: str          # Target audience (default: "general")
```

**Output:**
```python
{
    "markdown": str,    # Enhanced markdown with sections, TOC, etc.
    "summary": str      # Professional summary of the content
}
```

**Example:**
```python
result = improve_draft_activity(
    draft_markdown="# Python\n\n## Overview\nBasic intro",
    topic="Python",
    tone="professional",
    audience="developers"
)
# Returns:
# {
#   "markdown": "# Python - Professional Guide\n\n## Executive Summary\n...",
#   "summary": "Comprehensive professional guide to Python..."
# }
```

## Mock OpenAI Client

The `MockOpenAIClient` class provides deterministic responses for testing and local development:

```python
from shared.mock_openai_client import MockOpenAIClient

client = MockOpenAIClient()

# Generate content
result = client.generate_content(
    topic="Cloud Computing",
    tone="professional",
    audience="developers",
    length="medium"
)

# Generate draft
draft = client.generate_draft("Python", "casual", "beginners")

# Improve draft
improved = client.improve_draft(draft["markdown"], "Python", "casual", "beginners")
```

**Key Features:**
- Fully parameterized responses - same inputs always return same outputs
- No external API calls - works offline
- Perfect for unit testing and demonstrations
- Generates realistic markdown content

## HTTP API

### Endpoint: POST /api/orchestrate

**URL:** `http://localhost:7071/api/orchestrate`

**Request Headers:**
```
Content-Type: application/json
```

**Request Body (Minimal):**
```json
{
  "topic": "Python"
}
```

**Request Body (Full):**
```json
{
  "topic": "Machine Learning",
  "tone": "professional",
  "audience": "data-scientists"
}
```

**Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `topic` | string | Yes | — | The subject to generate content about |
| `tone` | string | No | "neutral" | Tone of content (e.g., "professional", "casual", "formal", "friendly") |
| `audience` | string | No | "general" | Target audience (e.g., "developers", "children", "technical") |

**Response (200 OK):**
```json
{
  "topic": "Machine Learning",
  "tone": "professional",
  "audience": "data-scientists",
  "draft": {
    "markdown": "# Machine Learning\n\n## Overview\n..."
  },
  "improved": {
    "markdown": "# Machine Learning - Professional Guide\n\n## Executive Summary\n...",
    "summary": "Comprehensive professional guide to Machine Learning..."
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "topic is required"
}
```

```json
{
  "error": "Invalid JSON in request body"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "An unexpected error occurred"
}
```

## Example Requests

### Using cURL

```bash
# Minimal request
curl -X POST http://localhost:7071/api/orchestrate \
  -H "Content-Type: application/json" \
  -d '{"topic": "Python"}'

# Full request
curl -X POST http://localhost:7071/api/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Cloud Computing",
    "tone": "professional",
    "audience": "architects"
  }'
```

### Using Python Requests

```python
import requests
import json

url = "http://localhost:7071/api/orchestrate"
payload = {
    "topic": "Kubernetes",
    "tone": "technical",
    "audience": "devops-engineers"
}

response = requests.post(url, json=payload)
result = response.json()

print(json.dumps(result, indent=2))
```

### Using PowerShell

```powershell
$url = "http://localhost:7071/api/orchestrate"
$body = @{
    topic = "Docker"
    tone = "professional"
    audience = "developers"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri $url -Method Post -Body $body -ContentType "application/json"
$response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 10 | Write-Output
```

### Using Postman

1. Create a new POST request
2. Set URL: `http://localhost:7071/api/orchestrate`
3. Go to Body tab, select "raw", change format to "JSON"
4. Paste:
```json
{
  "topic": "TypeScript",
  "tone": "educational",
  "audience": "web-developers"
}
```
5. Click Send

## Testing

### Unit Tests

Unit tests verify helper functions and mock client behavior:

```bash
python -m pytest tests/ -m unit
```

### Smoke Tests

Smoke tests verify function-level behavior:

```bash
python -m pytest tests/ -m smoke
```

### Integration Tests

Integration-style tests exercise orchestration logic:

```bash
python -m pytest tests/ -m smoke_integration
```

### Run All Tests

```bash
python run-tests.py
```

## Configuration Files

### `local.settings.json`
Contains local development settings:
- `FUNCTIONS_WORKER_RUNTIME`: Set to `python`
- `OPENAI_API_KEY`: Mock key for local development

### `host.json`
Azure Functions host configuration:
- Logging and Application Insights settings
- Function timeout (5 minutes)
- Extension bundle version

### `pytest.ini`
Test configuration:
- Test discovery paths
- Test markers (`unit`, `smoke`, `smoke_integration`)

## Troubleshooting

### "No job functions found"
**Problem:** Functions runtime can't find functions
**Solution:** Ensure `function_app.py` has HTTP trigger functions decorated with `@app.route()`

### Import errors
**Problem:** `ModuleNotFoundError: No module named 'orchestrations'`
**Solution:** 
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`
- Check that `__init__.py` files exist in package directories

### Port already in use
**Problem:** Port 7071 is already in use
**Solution:** Functions will automatically use a different port, check the startup message

### Activities not found
**Problem:** Orchestrator can't find activities
**Solution:** Ensure `orchestrations/activities/__init__.py` contains the activity functions

## Next Steps

1. **Extend activities** - Add more business logic to activities
2. **Add real OpenAI integration** - Replace mock client with actual OpenAI API
3. **Add persistence** - Store results in database or blob storage
4. **Deploy to Azure** - Use Azure Functions Core Tools to deploy
5. **Add monitoring** - Enable Application Insights for production monitoring

## Resources

- [Azure Functions Python Developer Guide](https://docs.microsoft.com/azure/azure-functions/functions-reference-python)
- [Durable Functions Overview](https://docs.microsoft.com/azure/azure-functions/durable/durable-functions-overview)
- [Azure Functions Core Tools](https://github.com/Azure/azure-functions-core-tools)
- [Pytest Documentation](https://docs.pytest.org/)

## License

This tutorial is for educational purposes.
