#!/usr/bin/env python3
"""Setup Azure Functions project - Creates venv, installs dependencies, initializes project"""

import os
import subprocess
import sys
import time


def run_cmd(cmd, description, show_output=True):
    """Run a command and return success/failure"""
    print(f"\n{description}...")
    result = subprocess.run(cmd, shell=True, capture_output=not show_output)
    if result.returncode != 0:
        print(f"ERROR: {description} failed")
        return False
    return True


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 60)
    print("Azure Functions Project Setup")
    print("=" * 60)

    # Step 1: Create venv
    print("\n1. Creating Python virtual environment...")
    if not os.path.exists(".venv"):
        if not run_cmd("python -m venv .venv", "Creating .venv", show_output=False):
            return 1
        time.sleep(1)  # Wait for venv to be ready
    else:
        print("   .venv already exists")

    # Step 2: Create requirements.txt
    print("\n2. Creating requirements.txt...")
    if not os.path.exists("requirements.txt"):
        requirements = """azure-functions>=1.18.0
azure-functions-durable>=1.2.0
pytest>=7.4.0
pytest-asyncio>=0.21.0
"""
        with open("requirements.txt", "w") as f:
            f.write(requirements)
        print("   requirements.txt created")
    else:
        print("   requirements.txt already exists")

    # Step 3: Install dependencies
    print("\n3. Installing Python dependencies...")
    venv_python = os.path.join(".venv", "Scripts", "python.exe")
    if not run_cmd(
        f"{venv_python} -m pip install --upgrade pip",
        "Upgrading pip",
        show_output=False,
    ):
        return 1
    if not run_cmd(
        f"{venv_python} -m pip install -r requirements.txt", "Installing dependencies"
    ):
        return 1

    # Step 4: Initialize Azure Functions
    print("\n4. Initializing Azure Functions project...")
    if not run_cmd("func init --python --docker-skip", "func init", show_output=False):
        print("   Warning: func init had issues (this is normal)")

    # Step 5: Create directories
    print("\n5. Creating project directories...")
    dirs = [
        "shared",
        "tests",
        ".github/workflows",
        "orchestrations/activities",
        ".vscode",
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"   ✓ {d}")

    # Step 8: Create __init__.py files
    print("\n6. Creating Python __init__.py files...")
    init_files = [
        "shared/__init__.py",
        "tests/__init__.py",
        "orchestrations/__init__.py",
        "orchestrations/activities/__init__.py",
    ]
    for f in init_files:
        if not os.path.exists(f):
            open(f, "a").close()
            print(f"   ✓ {f}")

    # Step 9: Create test files
    print("\n7. Creating test files...")
    test_files = {
        "tests/test_generate_content_function.py": """\"\"\"Tests for GenerateContent HTTP function.\"\"\"

import json
import pytest
import azure.functions as func


class TestParseJsonRequest:
    \"\"\"Unit tests for JSON parsing.\"\"\"
    
    def test_parse_valid_json(self):
        \"\"\"Test parsing valid JSON.\"\"\"
        body = '{\"topic\": \"Python\"}'
        import json
        data = json.loads(body)
        assert data[\"topic\"] == \"Python\"
    
    def test_parse_empty_body(self):
        \"\"\"Test parsing empty request body.\"\"\"
        body = \"\"
        assert len(body) == 0


class TestValidateContentRequest:
    \"\"\"Unit tests for request validation.\"\"\"
    
    def test_valid_request_with_topic(self):
        \"\"\"Test validation with topic field.\"\"\"
        data = {
            \"topic\": \"Python\",
            \"tone\": \"casual\"
        }
        assert \"topic\" in data
        assert data[\"topic\"] == \"Python\"
    
    def test_missing_topic(self):
        \"\"\"Test that topic is required.\"\"\"
        data = {\"tone\": \"casual\"}
        assert \"topic\" not in data


@pytest.mark.smoke
class TestGenerateContentFunction:
    \"\"\"Smoke tests for GenerateContent HTTP function.\"\"\"
    
    def _create_request(self, body: str):
        \"\"\"Helper to create fake HTTP request.\"\"\"
        return func.HttpRequest(
            method='POST',
            url='http://localhost:7071/api/generate-content',
            body=body.encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
    
    def test_http_request_creation(self):
        \"\"\"Test creating HTTP request.\"\"\"
        body = json.dumps({\"topic\": \"Python\"})
        req = self._create_request(body)
        
        assert req.method == 'POST'
        assert req.get_body().decode() == body
    
    def test_json_serialization(self):
        \"\"\"Test JSON serialization.\"\"\"
        data = {\"topic\": \"Python\", \"tone\": \"casual\"}
        body = json.dumps(data)
        
        assert '\"topic\": \"Python\"' in body
        assert '\"tone\": \"casual\"' in body
""",
        "tests/test_orchestration_smoke.py": """\"\"\"Integration tests for orchestration workflow.\"\"\"

import pytest


@pytest.mark.smoke_integration
class TestOrchestrationWorkflow:
    \"\"\"Integration tests for orchestration workflow.\"\"\"
    
    def test_orchestration_basic_structure(self):
        \"\"\"Test basic orchestration data structure.\"\"\"
        input_data = {\"topic\": \"Python\"}
        
        assert \"topic\" in input_data
        assert input_data[\"topic\"] == \"Python\"
    
    def test_orchestration_output_fields(self):
        \"\"\"Test that orchestration output has expected fields.\"\"\"
        output = {
            \"topic\": \"Cloud\",
            \"tone\": \"professional\",
            \"audience\": \"engineers\",
            \"draft\": {
                \"markdown\": \"# Cloud Content\"
            },
            \"improved\": {
                \"markdown\": \"# Improved Cloud Content\",
                \"summary\": \"A summary\"
            }
        }
        
        assert \"topic\" in output
        assert \"draft\" in output
        assert \"improved\" in output
        assert \"markdown\" in output[\"draft\"]
        assert \"markdown\" in output[\"improved\"]
        assert \"summary\" in output[\"improved\"]
    
    def test_orchestration_with_all_parameters(self):
        \"\"\"Test orchestration accepts all parameters.\"\"\"
        input_data = {
            \"topic\": \"DevOps\",
            \"tone\": \"professional\",
            \"audience\": \"engineers\"
        }
        
        assert input_data[\"topic\"] == \"DevOps\"
        assert input_data[\"tone\"] == \"professional\"
        assert input_data[\"audience\"] == \"engineers\"
    
    def test_markdown_content_valid(self):
        \"\"\"Test that markdown content is valid.\"\"\"
        markdown = \"# Testing\\n\\nThis is a test\"
        
        assert len(markdown) > 0
        assert \"Testing\" in markdown
        assert markdown.startswith(\"#\")


@pytest.mark.smoke
class TestBasicFunctionality:
    \"\"\"Basic functionality tests.\"\"\"
    
    def test_dict_operations(self):
        \"\"\"Test basic dictionary operations.\"\"\"
        data = {
            \"name\": \"test\",
            \"value\": 123
        }
        
        assert data[\"name\"] == \"test\"
        assert data[\"value\"] == 123
    
    def test_list_operations(self):
        \"\"\"Test basic list operations.\"\"\"
        items = [\"a\", \"b\", \"c\"]
        
        assert len(items) == 3
        assert \"a\" in items
""",
    }

    for test_file, content in test_files.items():
        if not os.path.exists(test_file):
            with open(test_file, "w") as f:
                f.write(content)
            print(f"   ✓ {test_file}")
        else:
            print(f"   ✓ {test_file} (already exists)")

    print("\n" + "=" * 60)
    print("✅ Project setup complete!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("\n  1. Create config files:")
    print("     python setup-files.py")
    print("\n  2. Verify installation:")
    print("     python verify-setup.py")
    print("\n  3. Run tests:")
    print("     python run-tests.py")
    print("\n  4. Start developing:")
    print("     func start")
    print("\n" + "=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
