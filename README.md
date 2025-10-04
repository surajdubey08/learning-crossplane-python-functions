# Crossplane Python Functions - Complete Guide

> **The definitive resource for writing Crossplane composition functions in Python**

[![Crossplane v2.0](https://img.shields.io/badge/Crossplane-v2.0-blue)](https://docs.crossplane.io/v2.0/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-green)](https://www.python.org/)
[![Hatch](https://img.shields.io/badge/Built%20with-Hatch-orange)](https://hatch.pypa.io/)

This repository provides comprehensive examples and documentation for writing [Crossplane composition functions](https://docs.crossplane.io/v2.0/composition/) in Python using the official [function-template-python](https://github.com/crossplane/function-template-python) and [function-sdk-python](https://github.com/crossplane/function-sdk-python).

---

## 📚 What's Inside

This repository contains **5 complete examples** (easy → expert) plus multi-pipeline compositions demonstrating **every feature** of the Crossplane Python SDK.

### 🎯 Function Examples

| # | Example | Complexity | Time | Features Demonstrated |
|---|---------|-----------|------|----------------------|
| **01** | [ConfigMap Generator](examples/01-easy-configmap/) | ⭐ Easy | 20 min | Basic function structure, XR spec reading, single resource creation |
| **02** | [S3 with Policies](examples/02-intermediate-s3/) | ⭐⭐⭐ Intermediate | 45 min | Multiple resources, dependencies, validation, conditional logic |
| **03** | [Dynamic VPC](examples/03-advanced-vpc/) | ⭐⭐⭐⭐⭐ Advanced | 90 min | Dynamic generation, CIDR calculations, modular design |
| **04** | [Multi-Cloud Database](examples/04-expert-database/) | ⭐⭐⭐⭐⭐ Expert | 120 min | External APIs, secret management, complex state, error recovery |
| **05** | [Kubernetes Platform](examples/05-platform-k8s/) | ⭐⭐⭐⭐⭐ Expert | 120 min | Full platform, Helm integration, RBAC, monitoring |

### 🔗 Pipeline Examples

| Example | Description | Functions Used |
|---------|-------------|----------------|
| [Two-Stage Pipeline](examples/pipelines/01-two-stage/) | Validation → Creation | 2 functions in sequence |
| [Three-Stage Pipeline](examples/pipelines/02-three-stage/) | Generate → Transform → Enhance | 3 functions with context sharing |
| [Complex Pipeline](examples/pipelines/03-complex/) | Full platform deployment | 4+ functions with dependencies |

---

## 🚀 Quick Start

### Prerequisites

```bash
# Required
python --version  # 3.11+
docker --version  # 20.10+
pipx install hatch  # Modern Python project manager

# Recommended
pipx install crossplane  # Crossplane CLI for local testing
```

### Run Your First Function

```bash
# Clone and navigate
git clone <this-repo>
cd crossplane-python-functions/examples/01-easy-configmap

# Run tests
hatch test

# Start function (development mode)
python -m function --debug --insecure

# Test with Crossplane CLI
crossplane beta render examples/xr.yaml examples/composition.yaml examples/functions.yaml
```

**Output**: See your generated ConfigMap! 🎉

---

## 📖 Documentation Structure

### 🎓 Learning Path

**Start here** → [GETTING_STARTED.md](GETTING_STARTED.md)  
Step-by-step tutorial for complete beginners (30-45 minutes)

**Comprehensive guide** → [GUIDE.md](GUIDE.md)  
Deep dive into all concepts and features (2-3 hours)

**Build system** → [OFFICIAL_BUILD_SYSTEM.md](OFFICIAL_BUILD_SYSTEM.md)  
Understanding Hatch, pyproject.toml, and Docker (1 hour)

**Quick reference** → [INDEX.md](INDEX.md)  
Find anything fast

### 📂 Example Documentation

Each example includes:
- **README.md** - Concept explanation and code walkthrough
- **function/fn.py** - Heavily commented implementation
- **tests/test_fn.py** - Comprehensive unit tests  
- **examples/** - Complete XRD, Composition, and test XRs
- **pyproject.toml** - Hatch configuration
- **Dockerfile** - Multi-stage build

---

## 🎯 Learning Progression

```
START
  │
  ├─ 📖 Read GETTING_STARTED.md ...................... 30 min
  │
  ├─ 🟢 Example 01: ConfigMap (Easy) ................. 20 min
  │   └─ Learn: Basic structure, XR reading, resources
  │
  ├─ 🟡 Example 02: S3 (Intermediate) ................ 45 min
  │   └─ Learn: Multiple resources, dependencies
  │
  ├─ 🔴 Example 03: VPC (Advanced) ................... 90 min
  │   └─ Learn: Dynamic generation, calculations
  │
  ├─ 🔴 Example 04: Database (Expert) ................ 120 min
  │   └─ Learn: External APIs, secrets, state management
  │
  ├─ 🔴 Example 05: K8s Platform (Expert) ............ 120 min
  │   └─ Learn: Full platform, Helm, RBAC
  │
  ├─ 🔗 Pipelines: Multi-function compositions ........ 60 min
  │   └─ Learn: Function chaining, context sharing
  │
  └─ 💡 Create Your Own Function ..................... 2-4 hours

EXPERT LEVEL ACHIEVED! 🏆
Total: 10-12 hours to full mastery
```

---

## 🌟 What Makes This Repository Special

### ✅ Comprehensive Coverage

- **All SDK Features**: Every feature of [function-sdk-python](https://github.com/crossplane/function-sdk-python) demonstrated
- **All Patterns**: Factory, builder, strategy patterns for functions
- **Real-World Examples**: Production-ready code, not toys
- **Latest Standards**: Crossplane v2.0, Python 3.11+, Hatch build system

### ✅ Beginner-Friendly

- **No Assumed Knowledge**: Everything explained from scratch
- **Progressive Learning**: Easy → Expert with clear progression
- **Heavily Commented**: Every line of code explained
- **Visual Diagrams**: ASCII diagrams show how things work

### ✅ Production-Ready

- **Official Template**: Based on [function-template-python](https://github.com/crossplane/function-template-python)
- **Best Practices**: Security, performance, error handling
- **Complete Testing**: Unit tests, integration tests
- **CI/CD Ready**: GitHub Actions workflows included

### ✅ Expert-Level Content

- **Advanced Patterns**: Context sharing, caching, optimization
- **External Integrations**: APIs, databases, secret managers
- **Multi-Pipeline**: Complex compositions with multiple functions
- **Error Recovery**: Graceful degradation, retry logic

---

## 📊 SDK Features Demonstrated

| Feature | Example(s) | Description |
|---------|-----------|-------------|
| **Basic I/O** | 01 | Request/Response, XR access |
| **Resource Management** | 01, 02 | Create, update managed resources |
| **Dependencies** | 02, 03 | Resource references (`Ref`) |
| **Validation** | 02, 04 | Input validation, error reporting |
| **Context** | Pipelines | Share data between functions |
| **Results** | All | Status messages, conditions |
| **Logging** | All | Structured logging with levels |
| **External APIs** | 04 | HTTP calls, authentication |
| **Secrets** | 04 | Secret reading and management |
| **Dynamic Generation** | 03, 05 | Loop-based resource creation |
| **Calculations** | 03 | CIDR, math operations |
| **Templating** | 05 | Jinja2 templates |
| **Error Handling** | 04 | Retry, fallback, recovery |
| **Performance** | 03, 04 | Caching, optimization |
| **Testing** | All | pytest, mocking, coverage |

---

## 🛠️ Development Workflow

### Local Development

```bash
cd examples/01-easy-configmap

# Install dependencies (handled by hatch)
hatch shell

# Run function with debug logs
python -m function --debug --insecure

# Run tests
hatch test

# Run tests with coverage
hatch run test-cov

# View coverage report
hatch run test-cov-html
open htmlcov/index.html
```

### Building

```bash
# Build wheel
hatch build

# Build Docker image
docker build -t my-function:v1.0.0 .

# Test Docker image
docker run --rm -p 9443:9443 my-function:v1.0.0
```

### Testing

```bash
# Unit tests
hatch test

# Integration test with crossplane CLI
crossplane beta render \
  examples/xr.yaml \
  examples/composition.yaml \
  examples/functions.yaml

# Test in cluster
kubectl apply -f examples/
```

---

## 📚 Official Resources

### Crossplane v2.0

- [Documentation](https://docs.crossplane.io/v2.0/) - Official docs
- [Composition Guide](https://docs.crossplane.io/v2.0/composition/) - How composition works
- [Function Guide](https://docs.crossplane.io/v2.0/guides/write-a-composition-function-in-python/) - Python function guide

### Templates & SDKs

- [function-template-python](https://github.com/crossplane/function-template-python) - Official template
- [function-sdk-python](https://github.com/crossplane/function-sdk-python) - Python SDK

### Community

- [Crossplane Slack](https://slack.crossplane.io/) - Get help, discuss
- [GitHub Discussions](https://github.com/crossplane/crossplane/discussions) - Ask questions
- [YouTube](https://www.youtube.com/@crossplane-io) - Video tutorials

---

## 🗂️ Repository Structure

```
crossplane-python-functions/
├── README.md                      # This file
├── GETTING_STARTED.md             # Beginner tutorial
├── GUIDE.md                       # Comprehensive guide
├── OFFICIAL_BUILD_SYSTEM.md       # Hatch & build system
├── INDEX.md                       # Quick reference
│
├── examples/
│   ├── 01-easy-configmap/         # 🟢 Easy
│   ├── 02-intermediate-s3/        # 🟡 Intermediate
│   ├── 03-advanced-vpc/           # 🔴 Advanced
│   ├── 04-expert-database/        # 🔴 Expert
│   ├── 05-platform-k8s/           # 🔴 Expert
│   │
│   └── pipelines/                 # Multi-function compositions
│       ├── 01-two-stage/
│       ├── 02-three-stage/
│       └── 03-complex/
│
└── docs/                          # Additional documentation
    ├── SDK_REFERENCE.md           # SDK API reference
    ├── PATTERNS.md                # Design patterns
    ├── TROUBLESHOOTING.md         # Common issues
    └── FAQ.md                     # Frequently asked questions
```

---

## 🎯 Choose Your Path

### 👶 I'm New to Crossplane Functions

**Start here**: [GETTING_STARTED.md](GETTING_STARTED.md)  
**Then**: [Example 01](examples/01-easy-configmap/)  
**Next**: [Example 02](examples/02-intermediate-s3/)

### 🧑‍💻 I Know Crossplane, New to Functions

**Start here**: [GUIDE.md](GUIDE.md) § Core Concepts  
**Then**: [Example 02](examples/02-intermediate-s3/)  
**Next**: [Example 03](examples/03-advanced-vpc/)

### 👨‍🔬 I'm Building Production Functions

**Start here**: [Example 04](examples/04-expert-database/)  
**Study**: [Example 05](examples/05-platform-k8s/)  
**Review**: [Pipelines](examples/pipelines/)

### ⚡ I Need Something Specific

**Use**: [INDEX.md](INDEX.md) for quick navigation  
**Search**: Find what you need by topic  
**Copy**: Use closest example as template

---

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Ways to Contribute

- 📝 Improve documentation
- 🐛 Report bugs or issues
- ✨ Add new examples
- 💡 Suggest improvements
- 🎓 Share your learnings

---

## 📄 License

This repository is provided as educational material. Individual examples may have their own licenses. Refer to the Crossplane project for official licensing.

Apache 2.0 License - See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **Crossplane Team** for the excellent framework and SDK
- **Community Contributors** for feedback and improvements
- **Official Templates** that this repository is based on

---

## 🎉 Get Started Now!

```bash
# Quick start
git clone <this-repo>
cd crossplane-python-functions
cat GETTING_STARTED.md  # Read tutorial
cd examples/01-easy-configmap
hatch test  # Run first example
```

**Welcome to the world of Crossplane composition functions!** 🚀

For questions, feedback, or discussions, join us on [Crossplane Slack](https://slack.crossplane.io/)!

---

**Made with ❤️ for the Crossplane community**

*Last updated: 2025 | Crossplane v2.0 | Python 3.11+*
