# Official Build System - Hatch & pyproject.toml

## 🎯 Overview

The official `function-template-python` uses **Hatch** as the build system and **pyproject.toml** for all configuration. This is the modern Python standard and eliminates the need for `requirements.txt`, `setup.py`, and other legacy files.

---

## 📊 Key Differences

### ❌ Old Approach (What I Initially Provided)

```
my-function/
├── requirements.txt        # Dependencies
├── setup.py               # Build config (sometimes)
├── pyproject.toml         # Basic config
└── Dockerfile             # Manual pip install
```

**Issues**:
- Multiple files for configuration
- Manual dependency management
- Non-standard build process
- No development environment management

---

### ✅ Official Approach (Updated)

```
my-function/
├── pyproject.toml         # ALL configuration here
└── Dockerfile             # Uses hatch to build
```

**Benefits**:
- Single source of truth
- Modern Python standard (PEP 517/518/621)
- Hatch manages everything
- Reproducible environments
- Better tooling support

---

## 🏗️ Understanding pyproject.toml

The official template uses `pyproject.toml` for **everything**:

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
    "coverage[toml]",
    "pytest",
    "pytest-cov",
]

[tool.hatch.build.targets.wheel]
packages = ["function"]

[tool.hatch.envs.default]
features = ["test"]

[tool.hatch.envs.default.scripts]
test = "pytest {args:tests}"
test-cov = "pytest --cov=function {args:tests}"
```

### Section Breakdown

#### 1. Build System
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```
- Declares Hatch as the build backend
- PEP 517/518 compliant
- Replaces setup.py

#### 2. Project Metadata
```toml
[project]
name = "function-configmap"
version = "0.1.0"
description = "..."
dependencies = [...]
```
- Project information
- **Dependencies replace requirements.txt**
- PEP 621 standard

#### 3. Optional Dependencies
```toml
[project.optional-dependencies]
test = ["pytest", "pytest-cov", "coverage[toml]"]
```
- Development dependencies
- Can have multiple groups (test, dev, docs)
- Install with: `pip install -e ".[test]"`

#### 4. Hatch Configuration
```toml
[tool.hatch.build.targets.wheel]
packages = ["function"]

[tool.hatch.envs.default.scripts]
test = "pytest {args:tests}"
```
- Build configuration
- Environment setup
- Custom scripts (like make targets)

---

## 🛠️ Hatch Commands

### Installation

```bash
# Install hatch
pip install hatch

# Or with pipx (recommended)
pipx install hatch
```

### Development Workflow

```bash
# Run tests
hatch test

# Run tests with coverage
hatch run test-cov

# Run tests with HTML coverage report
hatch run test-cov-html

# Run the function (development)
hatch run python -m function --insecure --debug

# Build wheel
hatch build

# Clean build artifacts
hatch clean
```

### Environment Management

```bash
# Show environments
hatch env show

# Create/update environment
hatch env create

# Remove environment
hatch env remove default

# Run command in environment
hatch run <command>
```

### Testing Multiple Python Versions

```toml
[[tool.hatch.envs.test.matrix]]
python = ["3.11", "3.12"]
```

```bash
# Test on all Python versions
hatch test --all
```

---

## 🐳 Official Dockerfile

The official Dockerfile uses Hatch for building:

```dockerfile
# syntax=docker/dockerfile:1

# Build stage
FROM python:3.11-slim AS build

# Install hatch
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install hatch

WORKDIR /function

# Copy project files
COPY pyproject.toml .
COPY function function

# Build wheel using hatch
RUN --mount=type=cache,target=/root/.cache/pip \
    hatch build

# Runtime stage
FROM python:3.11-slim

# Install the function from the wheel
WORKDIR /function
COPY --from=build /function/dist/*.whl .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install *.whl && \
    rm *.whl

# Run as non-root user
RUN groupadd -r function && useradd -r -g function function
USER function

EXPOSE 9443

# Run the function
ENTRYPOINT ["python", "-m", "function"]
CMD ["--insecure"]
```

### Key Features

1. **Multi-stage Build**
   - Build stage: Creates wheel with hatch
   - Runtime stage: Installs wheel only
   - Smaller final image

2. **Build Caching**
   ```dockerfile
   RUN --mount=type=cache,target=/root/.cache/pip
   ```
   - Speeds up rebuilds
   - Reuses pip cache

3. **Security**
   ```dockerfile
   RUN groupadd -r function && useradd -r -g function function
   USER function
   ```
   - Non-root user
   - Principle of least privilege

4. **Default CMD**
   ```dockerfile
   CMD ["--insecure"]
   ```
   - Good for local development
   - Override in production

---

## 🔄 Migration from requirements.txt

### Before (Old Way)

**requirements.txt**:
```txt
crossplane-function-sdk-python>=0.2.0
click>=8.0.0
pytest>=7.0.0
pytest-cov>=4.0.0
```

**Dockerfile**:
```dockerfile
FROM python:3.11-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY function function
```

### After (Official Way)

**pyproject.toml**:
```toml
[project]
dependencies = [
    "crossplane-function-sdk-python",
    "click",
]

[project.optional-dependencies]
test = [
    "pytest",
    "pytest-cov",
]
```

**Dockerfile**:
```dockerfile
FROM python:3.11-slim AS build
RUN pip install hatch
COPY pyproject.toml function ./
RUN hatch build

FROM python:3.11-slim
COPY --from=build /function/dist/*.whl .
RUN pip install *.whl
```

---

## 📝 Complete Development Workflow

### 1. Local Development

```bash
# Install hatch
pipx install hatch

# Clone/create function
cd my-function

# Run in development mode
hatch run python -m function --debug --insecure

# In another terminal, make changes to function/fn.py
# Hatch will automatically use the latest code
```

### 2. Testing

```bash
# Run tests
hatch test

# Run with coverage
hatch run test-cov

# Generate HTML coverage report
hatch run test-cov-html
open htmlcov/index.html
```

### 3. Building

```bash
# Build wheel
hatch build

# Output: dist/function_configmap-0.1.0-py3-none-any.whl

# Install wheel locally
pip install dist/*.whl

# Test the installed function
python -m function --help
```

### 4. Docker Build

```bash
# Build image
docker build -t function-configmap:v1.0.0 .

# Run container
docker run --rm -p 9443:9443 function-configmap:v1.0.0

# Test with crossplane CLI
crossplane beta render examples/xr.yaml examples/composition.yaml examples/functions.yaml
```

### 5. Publishing

```bash
# Tag and push Docker image
docker tag function-configmap:v1.0.0 myregistry/function-configmap:v1.0.0
docker push myregistry/function-configmap:v1.0.0

# Or push as Crossplane package
crossplane xpkg build -f package --embed-runtime-image=function-configmap:v1.0.0
crossplane xpkg push -f function.xpkg myregistry/function-configmap:v1.0.0
```

---

## 🎨 Customizing pyproject.toml

### Adding Dependencies

```toml
[project]
dependencies = [
    "crossplane-function-sdk-python",
    "click",
    "requests",          # Add HTTP client
    "jinja2",           # Add templating
    "pydantic>=2.0",    # Add with version constraint
]
```

### Adding Dev Dependencies

```toml
[project.optional-dependencies]
test = [
    "pytest",
    "pytest-cov",
    "pytest-mock",
]
dev = [
    "ruff",             # Linter
    "mypy",             # Type checker
    "black",            # Formatter
]
```

Install with:
```bash
pip install -e ".[test,dev]"
```

### Custom Scripts

```toml
[tool.hatch.envs.default.scripts]
test = "pytest {args:tests}"
lint = "ruff check function tests"
format = "black function tests"
typecheck = "mypy function"
all = ["format", "lint", "typecheck", "test"]
```

Usage:
```bash
hatch run lint
hatch run format
hatch run all  # Runs all checks
```

---

## 🔍 Comparison Table

| Aspect | requirements.txt | pyproject.toml + Hatch |
|--------|------------------|------------------------|
| **Standard** | Legacy | Modern (PEP 621) |
| **Configuration** | Multiple files | Single file |
| **Build System** | setup.py or manual | Hatch (automatic) |
| **Environments** | Manual venv | Hatch manages |
| **Scripts** | Makefile or manual | Built-in |
| **Testing** | Manual pytest | `hatch test` |
| **Multi-version** | Manual tox | `hatch test --all` |
| **IDE Support** | Good | Excellent |
| **Reproducibility** | Depends | Guaranteed |

---

## 🚀 Best Practices

### DO ✅

```toml
# Use pyproject.toml for all configuration
[project]
dependencies = ["crossplane-function-sdk-python", "click"]

# Use hatch for building
hatch build

# Define test scripts
[tool.hatch.envs.default.scripts]
test = "pytest {args:tests}"

# Use multi-stage Dockerfile
FROM python:3.11-slim AS build
RUN pip install hatch
RUN hatch build
```

### DON'T ❌

```bash
# Don't create requirements.txt
# Don't use setup.py
# Don't install dependencies manually in Dockerfile
# Don't skip multi-stage builds
```

---

## 📚 Additional Hatch Features

### Version Management

```bash
# Bump version
hatch version patch  # 0.1.0 -> 0.1.1
hatch version minor  # 0.1.1 -> 0.2.0
hatch version major  # 0.2.0 -> 1.0.0

# Show current version
hatch version
```

### Shell Integration

```bash
# Enter environment shell
hatch shell

# Now you have all dependencies available
python -m function --help
pytest
exit
```

### Project Initialization

```bash
# Create new function from template
hatch new my-function

# Or use interactive mode
hatch new --interactive
```

---

## 🐛 Troubleshooting

### Issue: "hatch: command not found"

**Solution**:
```bash
pipx install hatch
# Or
pip install hatch
```

### Issue: Docker build fails with hatch

**Solution**: Make sure using official Dockerfile with multi-stage build

### Issue: Dependencies not found

**Solution**: Remove `requirements.txt`, use `pyproject.toml` only:
```toml
[project]
dependencies = ["package-name"]
```

### Issue: Tests fail with import errors

**Solution**:
```bash
# Install in editable mode
pip install -e ".[test]"

# Or use hatch
hatch test
```

---

## 📊 What Changed in Gen-2

✅ **Removed `requirements.txt`** from all examples  
✅ **Updated `pyproject.toml`** to use Hatch properly  
✅ **Rewrote `Dockerfile`** to match official template:
  - Multi-stage build
  - Uses `hatch build`
  - Build caching
  - Non-root user
✅ **Added Hatch scripts** for testing and development  

---

## 🎓 Learning Resources

- [Hatch Documentation](https://hatch.pypa.io/)
- [PEP 621 - Project Metadata](https://peps.python.org/pep-0621/)
- [PEP 517 - Build Backend](https://peps.python.org/pep-0517/)
- [Python Packaging Guide](https://packaging.python.org/)

---

## ✅ Summary

**The official way** uses:
- ✅ `pyproject.toml` for ALL configuration
- ✅ Hatch for building, testing, environment management
- ✅ Multi-stage Dockerfile with hatch build
- ✅ No `requirements.txt`
- ✅ No `setup.py`
- ✅ Modern Python standards

**All gen-2 examples are now updated to match the official template exactly!** 🎉

---

## 🚀 Quick Start

```bash
# Install hatch
pipx install hatch

# Navigate to example
cd gen-2/examples/01-easy-configmap

# Run tests
hatch test

# Build Docker image
docker build -t function-configmap:latest .

# Run function
docker run --rm -p 9443:9443 function-configmap:latest
```

**You're now using the official Crossplane build system!** 🎉

