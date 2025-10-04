# Getting Started with Crossplane Python Functions

> **A complete beginner's guide to writing Crossplane composition functions in Python**

Based on the official [Crossplane v2.0 documentation](https://docs.crossplane.io/v2.0/) and [function-template-python](https://github.com/crossplane/function-template-python).

---

## Welcome! 👋

This guide will take you from zero to writing production-ready Crossplane composition functions in Python. By the end, you'll understand how functions work and have built your first working example.

**Time to Complete**: 45-60 minutes

---

## What You'll Build

We'll build a function that creates Kubernetes ConfigMaps from user input. This teaches you the core concepts that apply to all Crossplane functions.

**What you'll learn**:
- How Crossplane functions work
- Function project structure
- Reading Composite Resource (XR) specs
- Creating managed resources
- Testing functions locally
- Building and deploying containers

---

## Prerequisites

### Required Tools

```bash
# Python 3.11 or higher
python --version
# Output: Python 3.11.x or higher

# Docker for containers
docker --version
# Output: Docker version 20.x or higher

# Hatch for Python project management
pip install hatch
# or
pipx install hatch
```

### Recommended Tools

```bash
# Crossplane CLI for local testing
curl -sL "https://raw.githubusercontent.com/crossplane/crossplane/master/install.sh" | sh
mv crossplane /usr/local/bin/
crossplane --version
```

### Knowledge Prerequisites

You should be comfortable with:
- Basic Python (functions, classes, dictionaries)
- Basic Docker concepts
- Basic Kubernetes concepts (optional but helpful)

---

## Understanding Crossplane Functions

### What Problem Do They Solve?

Crossplane uses **Compositions** to define infrastructure. Traditional patch-and-transform compositions have limitations:
- Static YAML with limited logic
- Hard to validate complex inputs
- Can't call external APIs
- Limited transformation capabilities

**Functions** let you write custom logic in code to:
- Generate resources dynamically
- Validate inputs with complex rules
- Call external APIs (AWS, Azure, databases)
- Transform data programmatically
- Implement business logic

### How Functions Work

```
┌────────────────────────────────────────────────┐
│  User Creates Composite Resource (XR)         │
│  apiVersion: example.com/v1                    │
│  kind: XConfig                                 │
│  spec:                                         │
│    configName: my-config                       │
│    data:                                       │
│      key1: value1                              │
└───────────────┬────────────────────────────────┘
                │
                ▼
┌────────────────────────────────────────────────┐
│  Crossplane Composition (Pipeline Mode)        │
│                                                │
│  ┌──────────────┐      ┌──────────────┐       │
│  │  Function 1  │─────▶│  Function 2  │       │
│  │  (Validate)  │      │  (Create)    │       │
│  └──────────────┘      └──────────────┘       │
└───────────────┬────────────────────────────────┘
                │
                ▼
┌────────────────────────────────────────────────┐
│  Managed Resources Created                     │
│  apiVersion: v1                                │
│  kind: ConfigMap                               │
│  data: {key1: value1}                          │
└────────────────────────────────────────────────┘
```

### The Function Lifecycle

1. **User creates XR** - Defines desired state
2. **Crossplane calls function** - Sends RunFunctionRequest
3. **Function processes** - Reads spec, creates resources
4. **Function returns** - Sends RunFunctionResponse
5. **Crossplane creates resources** - Applies to cluster

---

## Step 1: Project Structure

A Crossplane function project looks like this:

```
my-function/
├── function/                # Your Python code
│   ├── __init__.py         # Package marker
│   ├── __main__.py         # Entry point (CLI)
│   └── fn.py               # ⭐ Main logic goes here
│
├── tests/                   # Unit tests
│   └── test_fn.py
│
├── package/                 # Function metadata
│   └── crossplane.yaml     # Package definition
│
├── examples/                # Test resources
│   ├── xrd.yaml            # XR type definition
│   ├── composition.yaml    # How to use function
│   ├── xr.yaml             # Example XR
│   └── functions.yaml      # Function installation
│
├── pyproject.toml          # ⭐ All configuration here
└── Dockerfile              # Container build
```

**Key files**:
- `function/fn.py` - Your function logic
- `pyproject.toml` - Dependencies and config
- `Dockerfile` - How to build container

---

## Step 2: Navigate to Example

Let's start with the easiest example:

```bash
cd examples/01-easy-configmap
ls -la
```

You should see the structure above.

---

## Step 3: Understanding the Code

### The Entry Point (`function/__main__.py`)

```python
import click
from crossplane.function import logging, runtime
from function import fn

@click.command()
@click.option("--debug", "-d", is_flag=True)
@click.option("--address", default="0.0.0.0:9443")
@click.option("--tls-certs-dir", envvar="TLS_SERVER_CERTS_DIR")
@click.option("--insecure", is_flag=True)
def cli(debug, address, tls_certs_dir, insecure):
    """Run the function"""
    level = logging.Level.DEBUG if debug else logging.Level.INFO
    logging.configure(level=level)
    runtime.serve(
        fn.FunctionRunner(),
        address,
        creds=runtime.load_credentials(tls_certs_dir),
        insecure=insecure,
    )

if __name__ == "__main__":
    cli()
```

**What this does**:
- Sets up CLI with options (--debug, --address, etc.)
- Configures logging
- Starts gRPC server with `runtime.serve()`
- Loads TLS certificates if provided

### The Main Function (`function/fn.py`)

Open `function/fn.py` and let's break it down:

#### Imports

```python
import grpc
from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1
```

- `grpc` - gRPC communication
- `logging` - SDK logging
- `resource` - Helper functions for resources
- `fnv1` - Protocol buffer types (Request/Response)
- `grpcv1` - gRPC service definition

#### The Function Class

```python
class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    def __init__(self):
        self.log = logging.get_logger()
```

Every function:
- Extends `FunctionRunnerServiceServicer`
- Implements `RunFunction` method
- Has a logger

#### The RunFunction Method

```python
def RunFunction(
    self, 
    req: fnv1.RunFunctionRequest,  # Input
    _: grpc.ServicerContext         # gRPC context (unused)
) -> fnv1.RunFunctionResponse:     # Output
```

**Input (`req`)** contains:
- `req.observed.composite.resource` - Current XR state
- `req.desired.resources` - Resources from previous functions
- `req.input` - Function-specific configuration
- `req.context` - Shared data between functions

**Output (`rsp`)** must contain:
- `rsp.desired.resources` - Resources you want created
- `rsp.desired.composite.resource` - Updated XR
- `rsp.results` - Status messages
- `rsp.context` - Data for next functions

#### Reading the XR

```python
# Get the composite resource
oxr = req.observed.composite.resource

# Get metadata
xr_name = oxr.get("metadata", {}).get("name", "unknown")

# Get spec (user's input)
spec = oxr.get("spec", {})

# Get specific fields with defaults
config_name = spec.get("configName", "default-config")
data = spec.get("data", {})
```

#### Creating Resources

```python
# Build resource as dictionary (standard Kubernetes format)
configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": config_name,
        "labels": {
            "managed-by": "crossplane"
        }
    },
    "data": data
}

# Add to desired state
resource.update(rsp.desired.resources["configmap"], configmap)
```

The key `"configmap"` uniquely identifies this resource.

#### Updating Status

```python
# Update XR status (users can see this)
status = {
    "configMapName": config_name,
    "ready": True
}
rsp.desired.composite.resource.update({"status": status})
```

#### Adding Results

```python
# Add result (shows as Condition on XR)
rsp.results.append(
    fnv1.Result(
        severity=fnv1.SEVERITY_NORMAL,
        message=f"ConfigMap '{config_name}' created"
    )
)
```

Severities:
- `SEVERITY_NORMAL` - Success
- `SEVERITY_WARNING` - Warning
- `SEVERITY_FATAL` - Error (stops pipeline)

---

## Step 4: Configuration (`pyproject.toml`)

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "function-configmap"
version = "0.1.0"
dependencies = [
    "crossplane-function-sdk-python",
    "click",
]

[project.optional-dependencies]
test = [
    "pytest",
    "pytest-cov",
    "coverage[toml]",
]

[tool.hatch.envs.default.scripts]
test = "pytest {args:tests}"
test-cov = "pytest --cov=function {args:tests}"
```

**No `requirements.txt` needed!** Everything is in `pyproject.toml`.

---

## Step 5: Run Tests

```bash
# Install hatch if not already
pipx install hatch

# Run tests
hatch test

# Run with coverage
hatch run test-cov
```

Expected output:
```
===== test session starts =====
tests/test_fn.py::test_creates_configmap PASSED
tests/test_fn.py::test_validates_input PASSED
===== 6 passed in 0.5s =====
```

✅ If tests pass, your function logic is correct!

---

## Step 6: Run Locally

```bash
# Run function with debug logs
python -m function --debug --insecure
```

Output:
```
INFO - Starting function
INFO - Function listening on 0.0.0.0:9443
```

The function is now running and waiting for requests!

---

## Step 7: Test with Crossplane CLI

In another terminal:

```bash
cd examples/01-easy-configmap

# Test function locally (no cluster needed!)
crossplane beta render \
  examples/xr.yaml \
  examples/composition.yaml \
  examples/functions.yaml
```

**Output**: You should see generated ConfigMap YAML!

```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: production-config
  labels:
    managed-by: crossplane
data:
  DATABASE_URL: postgres://...
  API_KEY: secret123
  # ... more data
```

🎉 **Your function works!**

---

## Step 8: Build Docker Image

```bash
# Build image
docker build -t function-configmap:v1.0.0 .

# Test image
docker run --rm -p 9443:9443 function-configmap:v1.0.0
```

The Dockerfile:
- Uses **multi-stage build** (smaller image)
- Builds wheel with **Hatch**
- Runs as **non-root user**
- Includes **TLS support**

---

## Step 9: Understand the Tests

Open `tests/test_fn.py`:

```python
def test_creates_configmap():
    """Test that function creates a ConfigMap"""
    runner = FunctionRunner()
    
    # Build test request
    req = fnv1.RunFunctionRequest()
    req.observed.composite.resource.update({
        "metadata": {"name": "test"},
        "spec": {
            "configName": "my-config",
            "data": {"key1": "value1"}
        }
    })
    
    # Run function
    rsp = runner.RunFunction(req, None)
    
    # Assert ConfigMap was created
    assert "configmap" in rsp.desired.resources
    cm = rsp.desired.resources["configmap"].resource
    assert cm["metadata"]["name"] == "my-config"
    assert cm["data"]["key1"] == "value1"
```

Tests are **unit tests** - no cluster or Docker needed!

---

## Step 10: Modify the Function

Let's add a feature! Edit `function/fn.py`:

Find this line (around line 85):

```python
configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    ...
}
```

Add a new annotation:

```python
configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": config_name,
        "annotations": {
            "created-by": "my-custom-function",  # Add this!
            "timestamp": "2025-01-01"             # And this!
        },
        "labels": {
            "managed-by": "crossplane"
        }
    },
    "data": data
}
```

Save and test:

```bash
# Run tests
hatch test

# Test locally
crossplane beta render examples/xr.yaml examples/composition.yaml examples/functions.yaml
```

You should see your new annotations in the output!

---

## What You've Learned

✅ How Crossplane functions work  
✅ Function project structure  
✅ Reading XR specs  
✅ Creating resources  
✅ Testing locally  
✅ Building Docker images  
✅ Using Hatch build system  

---

## Next Steps

### Explore More Examples

1. **[Example 02: S3 with Policies](examples/02-intermediate-s3/)** (Intermediate)
   - Multiple related resources
   - Resource dependencies
   - Input validation
   - Conditional logic

2. **[Example 03: Dynamic VPC](examples/03-advanced-vpc/)** (Advanced)
   - Dynamic resource generation
   - CIDR calculations
   - Modular code structure

3. **[Example 04: Multi-Cloud Database](examples/04-expert-database/)** (Expert)
   - External API calls
   - Secret management
   - Error recovery

4. **[Example 05: Kubernetes Platform](examples/05-platform-k8s/)** (Expert)
   - Helm integration
   - RBAC generation
   - Full platform deployment

### Deep Dive

Read **[GUIDE.md](GUIDE.md)** for:
- Complete SDK reference
- Design patterns
- Best practices
- Performance optimization
- Security considerations

### Deploy to Cluster

See deployment instructions in [GUIDE.md](GUIDE.md) § Deployment

---

## Common Questions

### How do I add dependencies?

Edit `pyproject.toml`:

```toml
[project]
dependencies = [
    "crossplane-function-sdk-python",
    "click",
    "requests",  # Add this
]
```

Then rebuild: `docker build -t my-function:v1 .`

### How do I debug?

```bash
# Run with debug logs
python -m function --debug --insecure

# Add logging in your code
self.log.debug("Detailed info")
self.log.info("General info")
self.log.warning("Something to watch")
self.log.error("Error occurred")
```

### How do I test without Crossplane CLI?

Use unit tests:

```bash
hatch test
```

Tests don't need Crossplane or Docker!

### Where do I put my logic?

In `function/fn.py`, in the `RunFunction` method.

---

## Troubleshooting

### "hatch: command not found"

```bash
pipx install hatch
```

### "No module named 'crossplane'"

```bash
# Install in editable mode
pip install -e ".[test]"
```

### "Port 9443 already in use"

```bash
# Use different port
python -m function --address 0.0.0.0:8080 --insecure
```

### Docker build fails

```bash
# Enable BuildKit
export DOCKER_BUILDKIT=1
docker build -t my-function:v1 .
```

---

## Resources

- [Crossplane v2.0 Docs](https://docs.crossplane.io/v2.0/)
- [Composition Functions Guide](https://docs.crossplane.io/v2.0/guides/write-a-composition-function-in-python/)
- [function-template-python](https://github.com/crossplane/function-template-python)
- [function-sdk-python](https://github.com/crossplane/function-sdk-python)
- [Crossplane Slack](https://slack.crossplane.io/)

---

## Congratulations! 🎉

You've successfully:
- ✅ Understood how Crossplane functions work
- ✅ Built and tested your first function
- ✅ Modified function code
- ✅ Built a Docker image

**You're now ready to write production Crossplane functions!**

Continue your journey with the intermediate and advanced examples, or dive into the comprehensive [GUIDE.md](GUIDE.md).

**Welcome to the Crossplane community! 🚀**
