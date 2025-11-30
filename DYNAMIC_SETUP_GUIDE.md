# Dynamic Setup for Azure Functions Orchestrations

## Overview

The dynamic setup system enables **agentic AI** to:

1. Accept text requirements from users
2. Generate complete orchestration and activity code
3. Create Azure Functions endpoints automatically
4. Build production-ready projects on demand

This transforms manual setup into an **automated, agent-driven infrastructure-as-code** system.

## How It Works

### Traditional Setup Flow
```
Manual Setup → Manual Coding → Manual Testing → Deploy
(Hours)        (Days)          (Hours)         (Manual)
```

### Agentic AI Setup Flow
```
Text Requirements → AI Generates Code → Auto Test → Deploy
(Minutes)          (AI Agent)         (Auto)      (CI/CD)
```

## Architecture

```
User Input (Text)
    ↓
[Agentic AI Agent]
    ↓
Parse & Validate Requirements
    ↓
Call setup-dynamic.py with:
    - requirements-*.json
    - --output-dir
    ↓
[Dynamic Setup Generator]
    ├─ Generate orchestrations/orchestrator.py
    ├─ Generate orchestrations/activities/__init__.py
    └─ Generate function_app.py
    ↓
Project Ready
    ↓
Auto Test → Deploy
```

## Requirements File Format

The requirements file (JSON) defines:

### 1. Project Metadata
```json
{
  "project_name": "AI Content Generator",
  "description": "Orchestrated content generation pipeline"
}
```

### 2. Orchestrations (API Endpoints)
```json
{
  "orchestrations": [
    {
      "name": "content-generator",
      "description": "Two-stage content generation",
      "inputs": [
        {
          "name": "topic",
          "type": "string",
          "description": "Topic to generate content about",
          "required": true
        }
      ]
    }
  ]
}
```

### 3. Activities (Workflow Steps)
```json
{
  "activities": [
    {
      "name": "generate_draft_activity",
      "description": "Generate initial draft",
      "inputs": [
        {
          "name": "topic",
          "type": "string",
          "description": "Topic to generate"
        }
      ],
      "outputs": {
        "markdown": "string - Generated markdown"
      }
    }
  ]
}
```

## Usage Examples

### Example 1: Using Example Requirements

```bash
python setup-dynamic.py --requirements requirements-example.json
```

This generates:
- ✓ orchestrations/orchestrator.py
- ✓ orchestrations/activities/__init__.py
- ✓ function_app.py

### Example 2: Custom Requirements

Create your own `my-requirements.json`:

```json
{
  "project_name": "Data Processing Pipeline",
  "description": "Multi-stage data processing workflow",
  "orchestrations": [
    {
      "name": "data-processor",
      "description": "Process and analyze data",
      "inputs": [
        {
          "name": "data_source",
          "type": "string",
          "required": true
        },
        {
          "name": "processing_mode",
          "type": "string",
          "default": "standard"
        }
      ]
    }
  ],
  "activities": [
    {
      "name": "extract_data_activity",
      "description": "Extract data from source",
      "inputs": [{"name": "source", "type": "string"}],
      "outputs": {"data": "array - Extracted records"}
    },
    {
      "name": "transform_data_activity",
      "description": "Transform and clean data",
      "inputs": [{"name": "raw_data", "type": "array"}],
      "outputs": {"cleaned": "array - Transformed records"}
    },
    {
      "name": "analyze_data_activity",
      "description": "Analyze processed data",
      "inputs": [{"name": "data", "type": "array"}],
      "outputs": {
        "summary": "string - Analysis summary",
        "metrics": "object - Key metrics"
      }
    }
  ]
}
```

Then generate:

```bash
python setup-dynamic.py --requirements my-requirements.json
```

### Example 3: Agentic AI Usage

```python
from agentic_ai import AIAgent
import json

class OrchestrationAgent(AIAgent):
    def run(self, user_requirements: str):
        """
        User: "I need a pipeline that validates emails, 
               enriches user data, and sends notifications"
        """
        
        # Step 1: Parse requirements
        spec = self.parse_requirements(user_requirements)
        
        # Step 2: Generate requirements file
        requirements = {
            "project_name": "Email Workflow",
            "description": spec.get("description"),
            "orchestrations": [
                {
                    "name": spec.get("workflow_name"),
                    "description": spec.get("description"),
                    "inputs": spec.get("inputs", [])
                }
            ],
            "activities": spec.get("activities", [])
        }
        
        # Step 3: Save requirements
        with open("generated-requirements.json", "w") as f:
            json.dump(requirements, f, indent=2)
        
        # Step 4: Generate orchestration
        subprocess.run([
            "python", "setup-dynamic.py",
            "--requirements", "generated-requirements.json"
        ])
        
        # Step 5: Run tests
        subprocess.run(["python", "run-tests.py"])
        
        # Step 6: Ready for deployment
        return {
            "status": "complete",
            "endpoints": [orch["name"] for orch in requirements["orchestrations"]],
            "activities": len(requirements["activities"])
        }

# Usage
agent = OrchestrationAgent()
result = agent.run("""
    Create a workflow that:
    1. Validates email addresses
    2. Enriches user profiles with external data
    3. Sends notification emails
    
    Each step should be an activity. Make it production-ready.
""")

print(f"✓ Generated {result['endpoints']} endpoints")
print(f"✓ Created {result['activities']} activities")
```

## Generated Files

### orchestrations/orchestrator.py

```python
def orchestrator_function_sync(input_data, openai_client=None):
    """Orchestrate the workflow"""
    
    # Step 1: Call activity 1
    activity1_result = openai_client.activity1(params)
    
    # Step 2: Call activity 2
    activity2_result = openai_client.activity2(activity1_result, params)
    
    # Return results
    return {
        "orchestration": "workflow-name",
        "status": "complete",
        "results": {...}
    }
```

### orchestrations/activities/__init__.py

```python
def generate_draft_activity(topic, tone="neutral", audience="general"):
    """Activity: Generate initial draft markdown for a topic"""
    return _client.generate_draft(topic, tone, audience)

def improve_draft_activity(draft_markdown, topic, tone="neutral", audience="general"):
    """Activity: Enhance and refine the draft"""
    return _client.improve_draft(draft_markdown, topic, tone, audience)
```

### function_app.py

```python
@app.route(route='content-generator', methods=['POST'])
def content_generator(req: func.HttpRequest) -> func.HttpResponse:
    """Start the content-generator orchestration"""
    
    req_body = req.get_json()
    result = orchestrator_function_sync(req_body, _client)
    
    return func.HttpResponse(
        json.dumps(result),
        status_code=200,
        mimetype="application/json"
    )
```

## Workflow

### Step 1: AI Agent Receives Requirements

```
User: "Create a pipeline that generates, validates, and publishes content"
```

### Step 2: Agent Creates Requirements File

The agent generates a JSON file with:
- Orchestration definition (API endpoint)
- Activities (workflow steps)
- Input/output schemas

### Step 3: Run Dynamic Setup

```bash
python setup-dynamic.py --requirements agent-generated.json
```

### Step 4: Generated Code is Ready

- Functions defined ✓
- Activities connected ✓
- HTTP endpoints created ✓
- Ready to test ✓

### Step 5: Auto-Test

```bash
python run-tests.py
pytest tests/ -v
```

### Step 6: Deploy

```bash
func azure functionapp publish <app-name>
```

## Integration with Mock OpenAI Client

The generated code automatically integrates with the mock client:

```python
from shared.mock_openai_client import MockOpenAIClient

_client = MockOpenAIClient()

def generate_draft_activity(topic, tone, audience):
    # Calls mock client for deterministic results
    return _client.generate_draft(topic, tone, audience)
```

When ready for production, swap the mock client:

```python
from openai import OpenAI

_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

The generated activities work with both!

## Benefits

### For Agentic AI
- ✅ Automated infrastructure generation
- ✅ No manual coding required
- ✅ Consistent patterns across projects
- ✅ Reproducible results
- ✅ Version control friendly

### For Developers
- ✅ Fast project creation
- ✅ Production-ready code
- ✅ Clear structure and patterns
- ✅ Easy to extend
- ✅ Testable from the start

### For Teams
- ✅ Standardized approach
- ✅ Reduced boilerplate
- ✅ Improved consistency
- ✅ Faster time-to-value
- ✅ Knowledge sharing

## Advanced Usage

### Multiple Orchestrations

```json
{
  "orchestrations": [
    {"name": "content-generator", ...},
    {"name": "data-validator", ...},
    {"name": "report-generator", ...}
  ],
  "activities": [...]
}
```

Each orchestration gets its own HTTP endpoint!

### Dynamic Activity Chains

Activities can be chained based on requirements:

```python
# Activity 1 output → Activity 2 input
activity1_result = _client.activity1(params)
activity2_result = _client.activity2(activity1_result)
activity3_result = _client.activity3(activity2_result)
```

### Conditional Logic

Requirements can specify conditional workflows:

```json
{
  "workflow": "if validation_passes then enrich else notify"
}
```

## Command Reference

```bash
# Basic usage
python setup-dynamic.py --requirements requirements.json

# Custom output directory
python setup-dynamic.py \
  --requirements requirements.json \
  --output-dir /path/to/project

# Custom mock client
python setup-dynamic.py \
  --requirements requirements.json \
  --mock-client custom_client.py
```

## Next Steps

1. **Create requirements file** - Define your orchestration
2. **Run dynamic setup** - Generate code automatically
3. **Test locally** - Verify with mock client
4. **Add real client** - Swap mock for production service
5. **Deploy** - Push to Azure Functions

## Resources

- `requirements-template.json` - Template for new requirements
- `requirements-example.json` - Complete working example
- `setup-dynamic.py` - The dynamic generator script
- `setup-files.py` - Original static setup (still available)

---

**The future of infrastructure: AI-driven, code-generated, production-ready! 🚀**
