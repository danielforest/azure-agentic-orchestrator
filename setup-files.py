#!/usr/bin/env python3
"""Create all configuration and Python files for Azure Functions project"""

import os
import json


def create_file(path, content):
    """Create a file with the given content"""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    # Always overwrite these files
    force_overwrite = [
        "function_app.py",
        "orchestrations/activities/__init__.py",
    ]
    if os.path.exists(path) and path not in force_overwrite:
        print(f"  ✓ {path} (already exists)")
        return

    with open(path, "w") as f:
        f.write(content)
    print(f"  ✓ {path}")


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 60)
    print("Creating configuration and Python files")
    print("=" * 60)

    # pytest.ini
    print("\n1. Test configuration:")
    create_file(
        "pytest.ini",
        """[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
markers =
    unit: Unit tests
    smoke: Smoke tests (function-level)
    smoke_integration: Smoke integration tests (orchestration-style)
""",
    )

    # host.json
    print("\n2. Azure Functions config:")
    create_file(
        "host.json",
        json.dumps(
            {
                "version": "2.0",
                "logging": {
                    "applicationInsights": {
                        "samplingSettings": {
                            "isEnabled": True,
                            "maxTelemetryItemsPerSecond": 20,
                        }
                    }
                },
                "extensionBundle": {
                    "id": "Microsoft.Azure.Functions.ExtensionBundle",
                    "version": "[4.*, 5.0.0)",
                },
                "functionTimeout": "00:05:00",
            },
            indent=2,
        ),
    )

    # local.settings.json
    print("\n3. Local development settings:")
    create_file(
        "local.settings.json",
        json.dumps(
            {
                "IsEncrypted": False,
                "Values": {
                    "AzureWebJobsStorage": "",
                    "FUNCTIONS_WORKER_RUNTIME": "python",
                    "OPENAI_API_KEY": "test-key-for-local-dev",
                },
            },
            indent=2,
        ),
    )

    # .vscode/settings.json
    print("\n4. VS Code settings:")
    create_file(
        ".vscode/settings.json",
        json.dumps(
            {
                "python.defaultInterpreterPath": ".venv\\Scripts\\python.exe",
                "azureFunctions.deploySubpath": ".",
                "azureFunctions.scmDoBuildDuringDeployment": "true",
                "azureFunctions.pythonVenv": ".venv",
                "azureFunctions.projectLanguage": "Python",
                "azureFunctions.projectRuntime": "~4",
                "azureFunctions.projectLanguageModel": 2,
                "python.linting.enabled": "true",
                "python.linting.ruffEnabled": "true",
                "python.testing.pytestEnabled": "true",
                "python.testing.unittestEnabled": "false",
                "python.testing.pytestArgs": ["tests"],
                "editor.codeActionsOnSave": {"source.fixAll": "explicit"},
            },
            indent=2,
        ),
    )

    # .vscode/extensions.json
    print("\n4b. VS Code extensions:")
    create_file(
        ".vscode/extensions.json",
        json.dumps(
            {
                "recommendations": [
                    "ms-azuretools.vscode-azurefunctions",
                    "ms-python.python",
                ]
            },
            indent=2,
        ),
    )

    # .vscode/launch.json
    print("\n5. VS Code debug config:")
    create_file(
        ".vscode/launch.json",
        json.dumps(
            {
                "version": "0.2.0",
                "configurations": [
                    {
                        "name": "Attach to Python Functions",
                        "type": "debugpy",
                        "request": "attach",
                        "connect": {"host": "localhost", "port": 9091},
                        "preLaunchTask": "func host start",
                    }
                ],
            },
            indent=2,
        ),
    )

    # .vscode/tasks.json
    print("\n6. VS Code tasks:")
    create_file(
        ".vscode/tasks.json",
        json.dumps(
            {
                "version": "2.0.0",
                "tasks": [
                    {
                        "type": "func",
                        "label": "func host start",
                        "command": "host start",
                        "problemMatcher": "$func-python-watch",
                        "isBackground": "true",
                        "dependsOn": "pip install (functions)",
                    },
                    {
                        "label": "pip install (functions)",
                        "type": "shell",
                        "osx": {
                            "command": "${config:azureFunctions.pythonVenv}/bin/python -m pip install -r requirements.txt"
                        },
                        "windows": {
                            "command": "${config:azureFunctions.pythonVenv}\\Scripts\\python -m pip install -r requirements.txt"
                        },
                        "linux": {
                            "command": "${config:azureFunctions.pythonVenv}/bin/python -m pip install -r requirements.txt"
                        },
                        "problemMatcher": [],
                    },
                ],
            },
            indent=2,
        ),
    )

    # function_app.py
    print("\n7. Functions entry point:")
    create_file(
        "function_app.py",
        """\"\"\"Azure Functions application entry point.\"\"\"

import azure.functions as func
import json

from orchestrations.orchestrator import orchestrator_function_sync
from shared.mock_openai_client import MockOpenAIClient

app = func.FunctionApp()

_client = MockOpenAIClient()


@app.route(route='orchestrate', methods=['POST'])
def orchestrate(req: func.HttpRequest) -> func.HttpResponse:
    \"\"\"Start the content generation orchestration.
    
    Request body JSON:
    {
        \"topic\": \"required string\",
        \"tone\": \"optional string (default: neutral)\",
        \"audience\": \"optional string (default: general)\"
    }
    
    Returns:
        200 JSON with orchestration results on success
        400 JSON error if topic is missing or invalid JSON
    \"\"\"
    try:
        req_body = req.get_json()
        topic = req_body.get('topic')
        
        if not topic:
            return func.HttpResponse(
                json.dumps({\"error\": \"topic is required\"}),
                status_code=400,
                mimetype=\"application/json\"
            )
        
        # Run orchestration synchronously (for testing/local development)
        result = orchestrator_function_sync(req_body, _client)
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200,
            mimetype=\"application/json\"
        )
    
    except ValueError:
        return func.HttpResponse(
            json.dumps({\"error\": \"Invalid JSON in request body\"}),
            status_code=400,
            mimetype=\"application/json\"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({\"error\": str(e)}),
            status_code=500,
            mimetype=\"application/json\"
        )
""",
    )

    # shared/mock_openai_client.py
    print("\n8. Mock OpenAI client:")
    create_file(
        "shared/mock_openai_client.py",
        """\"\"\"Mock OpenAI client for deterministic testing and local development.\"\"\"


class MockOpenAIClient:
    \"\"\"Provides deterministic, parameterized mock responses for OpenAI operations.\"\"\"
    
    def __init__(self, api_key=None):
        self.api_key = api_key or "mock-key"
    
    def generate_content(self, topic, tone="neutral", audience="general", length="short"):
        \"\"\"Generate content for a given topic.
        
        Args:
            topic: The topic to generate content about
            tone: Tone of the content (neutral, friendly, formal, etc.)
            audience: Target audience (general, technical, children, etc.)
            length: Content length (short, medium, long)
        
        Returns:
            dict with title, summary, bullet_points, and call_to_action
        \"\"\"
        title = f"Guide to {topic.title()}"
        summary = f"A comprehensive {length} guide about {topic} for a {audience} audience, written in a {tone} tone."
        
        bullet_points = [
            f"What is {topic}?",
            f"Key concepts in {topic}",
            f"Best practices for {topic}",
            f"Getting started with {topic}",
        ]
        
        call_to_action = f"Learn more about {topic} today!"
        
        return {
            "title": title,
            "summary": summary,
            "bullet_points": bullet_points,
            "call_to_action": call_to_action,
        }
    
    def generate_draft(self, topic, tone="neutral", audience="general"):
        \"\"\"Generate a draft markdown for the given topic.
        
        Args:
            topic: The topic to generate a draft about
            tone: Tone of the content (neutral, friendly, formal, etc.)
            audience: Target audience (general, technical, children, etc.)
        
        Returns:
            dict with markdown field containing draft content
        \"\"\"
        markdown = f\"\"\"# {topic.title()}

## Overview
This is a {tone} introduction to {topic} for a {audience} audience.

## Key Points
- **What is {topic}?** {topic} is an important concept.
- **Why does it matter?** Understanding {topic} helps in many areas.
- **How to get started:** Begin by learning the basics.

## Conclusion
{topic} is a valuable topic to explore further.
\"\"\"
        
        return {
            "markdown": markdown.strip(),
        }
    
    def improve_draft(self, draft_markdown, topic, tone="neutral", audience="general"):
        \"\"\"Improve a draft by adding refinements and additional sections.
        
        Args:
            draft_markdown: The original draft markdown content
            topic: The topic being discussed
            tone: Tone of the content (neutral, friendly, formal, etc.)
            audience: Target audience (general, technical, children, etc.)
        
        Returns:
            dict with improved markdown and summary
        \"\"\"
        improved_markdown = f\"\"\"# {topic.title()} - Professional Guide

## Executive Summary
This comprehensive guide explores {topic} from multiple perspectives, tailored for a {audience} audience.
The content adopts a {tone} tone to ensure accessibility and clarity.

## Table of Contents
1. Introduction
2. Core Concepts
3. Practical Applications
4. Best Practices
5. Resources

## 1. Introduction
{topic} has become increasingly important in modern contexts. This guide provides both foundational
and advanced insights into {topic}.

## 2. Core Concepts
- **Definition:** {topic} encompasses several related ideas and practices.
- **Historical Context:** Understanding the background of {topic} helps contextualize modern approaches.
- **Current Trends:** Recent developments in {topic} include innovative methodologies.

## 3. Practical Applications
{topic} can be applied in numerous real-world scenarios:
- Business and commerce
- Technology and innovation
- Education and training
- Personal development

## 4. Best Practices
1. Start with solid fundamentals
2. Practice regularly and consistently
3. Stay updated with latest developments
4. Engage with the community
5. Measure and track progress

## 5. Resources
Continue your learning journey with dedicated courses, books, and communities focused on {topic}.

## Conclusion
Mastering {topic} requires patience, practice, and persistence. Use the resources and strategies
outlined in this guide to deepen your understanding.
\"\"\"
        
        summary = f\"\"\"Comprehensive professional guide to {topic} for {audience} audience.
Includes introduction, core concepts, practical applications, best practices, and resources.
Written in a {tone} tone for maximum clarity and engagement.\"\"\"
        
        return {
            "markdown": improved_markdown.strip(),
            "summary": summary,
        }
""",
    )

    # orchestrations/orchestrator.py
    print("\n9a. Orchestrator function:")
    create_file(
        "orchestrations/orchestrator.py",
        """\"\"\"Main orchestrator for content generation workflow.\"\"\"

from orchestrations.activities import generate_draft_activity, improve_draft_activity


def orchestrator_function(context, input_data):
    \"\"\"Orchestrate the content generation workflow.
    
    Workflow:
    1. Generate draft content using generate_draft_activity
    2. Improve the draft using improve_draft_activity
    3. Return combined results
    
    Args:
        context: Durable Functions orchestration context
        input_data: dict with topic, tone, audience
            {
                "topic": str (required),
                "tone": str (optional, default "neutral"),
                "audience": str (optional, default "general")
            }
    
    Returns:
        dict with orchestration results including draft and improved versions
    \"\"\"
    topic = input_data.get("topic")
    tone = input_data.get("tone", "neutral")
    audience = input_data.get("audience", "general")
    
    # Step 1: Generate draft
    draft_result = yield context.call_activity(
        "generate_draft_activity",
        {
            "topic": topic,
            "tone": tone,
            "audience": audience,
        }
    )
    
    # Step 2: Improve draft
    improved_result = yield context.call_activity(
        "improve_draft_activity",
        {
            "draft_markdown": draft_result["markdown"],
            "topic": topic,
            "tone": tone,
            "audience": audience,
        }
    )
    
    # Return combined results
    return {
        "topic": topic,
        "tone": tone,
        "audience": audience,
        "draft": {
            "markdown": draft_result["markdown"],
        },
        "improved": {
            "markdown": improved_result["markdown"],
            "summary": improved_result["summary"],
        },
    }


def orchestrator_function_sync(input_data, openai_client):
    \"\"\"Synchronous version of orchestrator for testing without Durable context.
    
    Args:
        input_data: dict with topic, tone, audience
        openai_client: Mock OpenAI client instance
    
    Returns:
        dict with orchestration results
    \"\"\"
    topic = input_data.get("topic")
    tone = input_data.get("tone", "neutral")
    audience = input_data.get("audience", "general")
    
    # Step 1: Generate draft
    draft_result = openai_client.generate_draft(topic, tone, audience)
    
    # Step 2: Improve draft
    improved_result = openai_client.improve_draft(
        draft_result["markdown"], topic, tone, audience
    )
    
    # Return combined results
    return {
        "topic": topic,
        "tone": tone,
        "audience": audience,
        "draft": {
            "markdown": draft_result["markdown"],
        },
        "improved": {
            "markdown": improved_result["markdown"],
            "summary": improved_result["summary"],
        },
    }
""",
    )

    # orchestrations/activities/__init__.py
    print("\n10. Activities module:")
    create_file(
        "orchestrations/activities/__init__.py",
        """\"\"\"Durable Functions activity definitions.\"\"\"

from shared.mock_openai_client import MockOpenAIClient

_client = MockOpenAIClient()


def generate_draft_activity(topic, tone="neutral", audience="general"):
    \"\"\"Activity: Generate a draft using the mock OpenAI client.
    
    Args:
        topic: Topic to generate draft for
        tone: Tone of the content (neutral, friendly, formal, etc.)
        audience: Target audience (general, technical, children, etc.)
    
    Returns:
        dict with markdown field
    \"\"\"
    return _client.generate_draft(topic, tone, audience)


def improve_draft_activity(draft_markdown, topic, tone="neutral", audience="general"):
    \"\"\"Activity: Improve a draft using the mock OpenAI client.
    
    Args:
        draft_markdown: The original draft markdown
        topic: Topic being improved
        tone: Tone of the content
        audience: Target audience
    
    Returns:
        dict with improved markdown and summary
    \"\"\"
    return _client.improve_draft(draft_markdown, topic, tone, audience)
""",
    )

    print("\n" + "=" * 60)
    print("✅ All configuration files created!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("\n  1. Verify installation:")
    print("     python verify-setup.py")
    print("\n  2. Run tests:")
    print("     python run-tests.py")
    print("\n  3. Add test files (if not already done):")
    print("     - Copy test code from YOUTUBE_STEP_BY_STEP.md")
    print("\n  4. Start developing:")
    print("     func start")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
