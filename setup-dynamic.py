#!/usr/bin/env python3
"""Dynamic setup for Azure Functions project - Generates orchestrations based on requirements"""

import os
import json
import argparse
from typing import Dict, List


def create_file(path: str, content: str, force_overwrite: bool = False) -> None:
    """Create a file with the given content"""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    # Always overwrite these files
    force_overwrite_list = [
        "function_app.py",
        "orchestrations/activities/__init__.py",
        "orchestrations/orchestrator.py",
    ]

    if (
        os.path.exists(path)
        and path not in force_overwrite_list
        and not force_overwrite
    ):
        print(f"  ✓ {path} (already exists)")
        return

    with open(path, "w") as f:
        f.write(content)
    print(f"  ✓ {path}")


def generate_activity_code(
    activity_name: str, description: str, inputs: List[Dict], outputs: Dict
) -> str:
    """Generate activity function code from requirements"""

    # Build input parameters
    input_params = ", ".join([f"{inp['name']}: {inp['type']}" for inp in inputs])
    default_params = ", ".join(
        [
            f"{inp['name']}={inp.get('default', '"default"')}"
            for inp in inputs
            if "default" in inp
        ]
    )

    input_signature = f"({input_params})" if input_params else "()"

    # Build docstring inputs
    input_docs = "\n    ".join(
        [f"{inp['name']}: {inp.get('description', inp['type'])}" for inp in inputs]
    )

    # Build output docs
    output_docs = json.dumps(outputs, indent=8)

    code = f'''def {activity_name}({input_params}):
    """Activity: {description}
    
    Args:
        {input_docs}
    
    Returns:
        dict with fields: {output_docs}
    """
    return _client.{activity_name.replace("_activity", "")}({", ".join([inp["name"] for inp in inputs])})
'''
    return code


def generate_orchestrator_code(
    orchestration_name: str, activities: List[Dict], description: str
) -> str:
    """Generate orchestrator function code from requirements"""

    # Build activity calls
    activity_calls = []
    for activity in activities:
        params = ", ".join(
            [
                f'"{p["name"]}": input_data.get("{p["name"]}", "{p.get("default", "")}")'
                for p in activity.get("inputs", [])
            ]
        )
        activity_calls.append(f"""    # Step {activities.index(activity) + 1}: {activity["description"]}
    {activity["name"]}_result = _client.{activity["name"].replace("_activity", "")}({params.replace('"', "")})""")

    activity_call_str = "\n".join(activity_calls)

    code = f'''"""Main orchestrator for {orchestration_name} workflow."""

from shared.mock_openai_client import MockOpenAIClient

_client = MockOpenAIClient()


def orchestrator_function_sync(input_data, openai_client=None):
    """Orchestrate the {orchestration_name} workflow.
    
    Description: {description}
    
    Workflow:
{chr(10).join([f"    {i + 1}. {a['description']}" for i, a in enumerate(activities)])}
    
    Args:
        input_data: dict with required fields
        openai_client: Mock OpenAI client instance
    
    Returns:
        dict with orchestration results
    """
    if openai_client is None:
        openai_client = _client
    
{activity_call_str}
    
    # Return combined results
    return {{
        "orchestration": "{orchestration_name}",
        "status": "complete",
        "results": {{
{chr(10).join([f'            "{a["name"]}": {a["name"]}_result,' for a in activities])}
        }}
    }}
'''
    return code


def generate_activities_init(activities: List[Dict]) -> str:
    """Generate activities/__init__.py with all activity functions"""

    activity_functions = []

    for activity in activities:
        input_params = ", ".join(
            [
                f"{inp['name']}: {inp.get('type', 'str')}"
                for inp in activity.get("inputs", [])
            ]
        )

        code = f'''def {activity["name"]}({input_params}):
    """Activity: {activity["description"]}
    
    Returns:
        dict with orchestration results
    """
    return _client.{activity["name"].replace("_activity", "")}({", ".join([inp["name"] for inp in activity.get("inputs", [])])})
'''
        activity_functions.append(code)

    content = '''"""Durable Functions activity definitions - Generated from requirements."""

from shared.mock_openai_client import MockOpenAIClient

_client = MockOpenAIClient()


'''
    content += "\n\n".join(activity_functions)

    return content


def generate_function_app(orchestrations: List[Dict]) -> str:
    """Generate function_app.py with orchestration routes"""

    routes = []
    for orch in orchestrations:
        route_name = orch["name"].lower()
        func_name = orch["name"].replace("-", "_")

        route = f'''@app.route(route='{route_name}', methods=['POST'])
def {func_name}(req: func.HttpRequest) -> func.HttpResponse:
    """Start the {orch["name"]} orchestration.
    
    Description: {orch["description"]}
    
    Request body JSON:
    {{
{chr(10).join([f'        "{inp["name"]}": "{inp.get("type", "string")}",' for inp in orch.get("inputs", [])])}
    }}
    
    Returns:
        200 JSON with orchestration results on success
        400 JSON error if validation fails
    """
    try:
        req_body = req.get_json()
        
        # Import orchestrator
        from orchestrations.orchestrator import orchestrator_function_sync
        
        # Run orchestration
        result = orchestrator_function_sync(req_body, _client)
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200,
            mimetype="application/json"
        )
    
    except ValueError:
        return func.HttpResponse(
            json.dumps({{"error": "Invalid JSON in request body"}}),
            status_code=400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({{"error": str(e)}}),
            status_code=500,
            mimetype="application/json"
        )
'''
        routes.append(route)

    content = '''"""Azure Functions application entry point - Generated from requirements."""

import azure.functions as func
import json

from shared.mock_openai_client import MockOpenAIClient

app = func.FunctionApp()

_client = MockOpenAIClient()


'''
    content += "\n\n".join(routes)

    return content


def parse_requirements_file(filepath: str) -> Dict:
    """Parse requirements from JSON/YAML file"""

    with open(filepath, "r") as f:
        if filepath.endswith(".json"):
            return json.load(f)
        else:
            # Simple YAML-like parsing
            import yaml

            return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(
        description="Generate Azure Functions orchestration files from requirements"
    )

    parser.add_argument(
        "--requirements",
        type=str,
        required=True,
        help="Path to requirements file (JSON or YAML)",
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default=".",
        help="Output directory for generated files",
    )

    parser.add_argument(
        "--mock-client",
        type=str,
        default="mock_openai_client.py",
        help="Mock client implementation file",
    )

    args = parser.parse_args()

    os.chdir(args.output_dir)

    print("=" * 60)
    print("Generating Azure Functions Orchestration Files")
    print("=" * 60)

    # Parse requirements
    print(f"\n1. Reading requirements from: {args.requirements}")
    requirements = parse_requirements_file(args.requirements)

    print(f"   Project: {requirements.get('project_name', 'Unknown')}")
    print(f"   Description: {requirements.get('description', 'No description')}")

    # Create directory structure
    print("\n2. Creating directory structure:")
    dirs = [
        "orchestrations",
        "orchestrations/activities",
        "shared",
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"   ✓ {d}")

    # Generate activities
    print("\n3. Generating activities:")
    activities = requirements.get("activities", [])

    for activity in activities:
        print(f"   ✓ {activity['name']}")

    # Generate activities/__init__.py
    print("\n4. Creating activities module:")
    activities_code = generate_activities_init(activities)
    create_file(
        "orchestrations/activities/__init__.py", activities_code, force_overwrite=True
    )

    # Generate orchestrator
    print("\n5. Creating orchestrator:")
    orchestrations = requirements.get("orchestrations", [])

    for orch in orchestrations:
        print(f"   ✓ {orch['name']}")

    orchestrator_code = generate_orchestrator_code(
        orchestrations[0]["name"] if orchestrations else "main",
        activities,
        requirements.get("description", "Generated orchestration"),
    )
    create_file(
        "orchestrations/orchestrator.py", orchestrator_code, force_overwrite=True
    )

    # Generate function_app.py
    print("\n6. Creating function_app.py:")
    function_app_code = generate_function_app(orchestrations)
    create_file("function_app.py", function_app_code, force_overwrite=True)

    print("\n" + "=" * 60)
    print("✅ Orchestration files generated successfully!")
    print("=" * 60)
    print("\n📝 Generated files:")
    print("   ✓ orchestrations/orchestrator.py")
    print("   ✓ orchestrations/activities/__init__.py")
    print("   ✓ function_app.py")
    print("\n🚀 Next steps:")
    print("   1. Review generated files")
    print("   2. Run tests: python run-tests.py")
    print("   3. Start functions: func host start")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
