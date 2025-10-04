# Gen-2 Index - Quick Navigation

## 📖 Documentation Files

| File | Description | When to Read |
|------|-------------|--------------|
| [README.md](README.md) | Complete beginner's guide to Crossplane functions | Start here for comprehensive understanding |
| [GETTING_STARTED.md](GETTING_STARTED.md) | Step-by-step tutorial to build your first function | Follow this to get hands-on experience |
| This file (INDEX.md) | Navigation guide | Use as a quick reference |

---

## 🎯 Example Functions

### Level 1: Easy
**[01-easy-configmap](examples/01-easy-configmap/)**

Creates a simple Kubernetes ConfigMap.

**Concepts Covered**:
- Basic function structure
- Reading XR spec
- Creating a single resource
- Updating XR status
- Basic error handling

**Estimated Time**: 20 minutes

**Files**:
- `README.md` - Detailed explanation
- `function/fn.py` - 120 lines of well-commented code
- `tests/test_fn.py` - 6 unit tests
- `examples/` - Complete working example

**Start Here If**: You're completely new to Crossplane functions

---

### Level 2: Intermediate
**[02-intermediate-s3](examples/02-intermediate-s3/)**

Creates an S3 bucket with versioning, lifecycle rules, policies, and public access blocking.

**Concepts Covered**:
- Multiple related resources
- Resource dependencies and references
- Conditional resource creation
- Input validation (bucket names, regions, JSON)
- Factory pattern for resource creation
- Error collection and reporting

**Estimated Time**: 45 minutes

**Files**:
- `README.md` - Comprehensive guide
- `function/fn.py` - 350+ lines with validation
- `examples/` - Production-ready S3 setup

**Start Here If**: You understand the basics and want to learn resource relationships

---

### Level 3: Advanced
**[03-advanced-vpc](examples/03-advanced-vpc/)**

Creates a complete VPC with dynamic subnet generation, NAT gateways, route tables, and security groups.

**Concepts Covered**:
- Dynamic resource generation
- CIDR calculation and IP address manipulation
- Modular code organization
- Helper classes (CIDRCalculator, ResourceFactory)
- Complex resource dependencies
- Performance optimization
- Advanced error handling

**Estimated Time**: 90 minutes

**Files**:
- `README.md` - Advanced guide
- `function/fn.py` - Main orchestrator
- `function/cidr_calculator.py` - CIDR utilities
- `function/resource_factory.py` - Resource factories
- `examples/` - Complete networking stack

**Start Here If**: You're comfortable with intermediate concepts and want to learn advanced patterns

---

## 🚀 Quick Start Paths

### Path 1: "I Just Want to Get Started"

1. Read: [GETTING_STARTED.md](GETTING_STARTED.md)
2. Follow: Steps 1-7 in the tutorial
3. Study: [01-easy-configmap](examples/01-easy-configmap/)
4. Modify: Change the example to create something else

**Time**: 1 hour

---

### Path 2: "I Want to Understand Everything"

1. Read: [README.md](README.md) - Full guide (2 hours)
2. Study: All three examples in order (4 hours)
3. Practice: Create your own function (2-4 hours)

**Time**: 8-10 hours

---

### Path 3: "I Need to Build Something Specific"

1. Skim: [README.md](README.md) - Focus on relevant sections
2. Find: Similar example to your use case
3. Copy: Relevant example as starting point
4. Modify: Adapt to your needs
5. Reference: README sections as needed

**Time**: Varies by complexity

---

## 📚 Learning Progression

```
┌─────────────────────────────────────────────────────────┐
│                    Learning Path                        │
└─────────────────────────────────────────────────────────┘

1. START: Read GETTING_STARTED.md
   │
   ├─ Follow Step-by-Step Tutorial
   │  └─ Build and test ConfigMap example
   │
2. BASICS: Example 01 - Easy ConfigMap
   │
   ├─ Understand function structure
   ├─ Learn request/response flow
   └─ Practice reading XR spec
   │
3. INTERMEDIATE: Example 02 - S3 Bucket
   │
   ├─ Master resource relationships
   ├─ Implement validation
   └─ Handle complex configurations
   │
4. ADVANCED: Example 03 - VPC Networking
   │
   ├─ Build modular functions
   ├─ Perform calculations
   ├─ Generate resources dynamically
   └─ Optimize performance
   │
5. CREATE: Your Own Function
   │
   ├─ Choose a use case
   ├─ Copy closest example
   ├─ Modify and test
   └─ Deploy to cluster
   │
6. MASTER: Contribute & Share
   └─ Share with community
```

---

## 🔍 Find What You Need

### I want to learn about...

#### **Basic Concepts**
- **What are functions?** → README.md § "What Are Crossplane Functions?"
- **How do functions work?** → README.md § "Core Concepts"
- **Function I/O** → README.md § "Request Structure" & "Response Structure"

#### **Writing Functions**
- **Function structure** → GETTING_STARTED.md § Step 3
- **Reading XR data** → 01-easy-configmap/README.md
- **Creating resources** → 01-easy-configmap/function/fn.py
- **Updating status** → All examples § "Updating Status"

#### **Multiple Resources**
- **Resource relationships** → 02-intermediate-s3/README.md
- **Resource references** → 02-intermediate-s3/README.md § "Resource References"
- **Conditional creation** → 02-intermediate-s3/function/fn.py

#### **Advanced Topics**
- **Dynamic generation** → 03-advanced-vpc/README.md
- **CIDR calculations** → 03-advanced-vpc/function/cidr_calculator.py
- **Modular design** → 03-advanced-vpc/function/
- **Performance** → 03-advanced-vpc/README.md § "Performance Considerations"

#### **Testing**
- **Unit tests** → Any example § tests/test_fn.py
- **Local testing** → GETTING_STARTED.md § Step 7
- **Test patterns** → 02-intermediate-s3/tests/test_fn.py

#### **Deployment**
- **Building containers** → GETTING_STARTED.md § Step 6
- **Pushing to registry** → README.md § "Building & Deployment"
- **Installing in cluster** → GETTING_STARTED.md § "Deploy to a Cluster"

#### **Debugging**
- **Logging** → README.md § "Debugging Tips"
- **Common issues** → GETTING_STARTED.md § "Common Issues & Solutions"
- **Error handling** → 02-intermediate-s3/function/fn.py

---

## 📖 Code Examples by Topic

### Reading XR Spec
```python
# See: 01-easy-configmap/function/fn.py lines 40-50
oxr = req.observed.composite.resource
spec = oxr.get("spec", {})
value = spec.get("fieldName", "default")
```

### Creating a Resource
```python
# See: 01-easy-configmap/function/fn.py lines 80-95
resource_dict = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {"name": "my-config"},
    "data": {"key": "value"}
}
resource.update(rsp.desired.resources["key"], resource_dict)
```

### Validation
```python
# See: 02-intermediate-s3/function/fn.py lines 110-150
errors = []
if not required_field:
    errors.append("Field is required")
if errors:
    for error in errors:
        rsp.results.append(fnv1.Result(
            severity=fnv1.SEVERITY_FATAL,
            message=error
        ))
    return rsp
```

### Resource References
```python
# See: 02-intermediate-s3/function/fn.py lines 250-260
resource = {
    "spec": {
        "forProvider": {
            "bucketRef": {
                "name": bucket_name  # Reference another resource
            }
        }
    }
}
```

### Factory Pattern
```python
# See: 03-advanced-vpc/function/resource_factory.py
class ResourceFactory:
    @staticmethod
    def create_vpc(name: str, cidr: str) -> dict:
        return {"apiVersion": "...", "kind": "VPC", ...}
```

---

## 🛠️ Cheat Sheet

### Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=function

# Build Docker image
docker build . --tag=my-function:v1.0.0

# Test locally (requires crossplane CLI)
crossplane beta render examples/xr.yaml examples/composition.yaml examples/functions.yaml

# Push to registry
docker push myregistry/my-function:v1.0.0
```

### File Locations

```
function/fn.py           # Your main logic
tests/test_fn.py         # Unit tests
package/crossplane.yaml  # Function metadata
examples/xr.yaml         # Test input
examples/xrd.yaml        # XR definition
examples/composition.yaml # Composition using function
Dockerfile               # Container build
requirements.txt         # Python dependencies
```

---

## 💡 Tips & Best Practices

### For Beginners
1. Start with 01-easy-configmap
2. Run and modify the example before writing your own
3. Use print statements / logging liberally
4. Test often with pytest

### For Intermediate Users
1. Study 02-intermediate-s3 validation patterns
2. Use factory functions for cleaner code
3. Write comprehensive tests
4. Think about error cases

### For Advanced Users
1. Review 03-advanced-vpc modular design
2. Optimize for performance
3. Consider caching with context
4. Document your code thoroughly

---

## 🆘 Getting Help

### Resources in This Repo
- Each example has a detailed README
- Code is heavily commented
- Tests show expected behavior

### External Resources
- [Crossplane Docs](https://docs.crossplane.io/)
- [Function SDK Python](https://github.com/crossplane/function-sdk-python)
- [Crossplane Slack](https://slack.crossplane.io/)
- [GitHub Discussions](https://github.com/crossplane/crossplane/discussions)

### Common Questions

**Q: Where do I start?**  
A: [GETTING_STARTED.md](GETTING_STARTED.md)

**Q: How do I test without a cluster?**  
A: Use pytest for unit tests, or `crossplane beta render` for integration tests

**Q: My function isn't working. How do I debug?**  
A: Check logs with `kubectl logs`, add more logging in your function, and test locally first

**Q: Can I use external libraries?**  
A: Yes! Add them to requirements.txt and rebuild the Docker image

**Q: How do I make API calls?**  
A: Use `requests` or `httpx` library, add to requirements.txt

---

## 📊 Comparison Table

| Feature | Easy | Intermediate | Advanced |
|---------|------|--------------|----------|
| Lines of code | ~120 | ~350 | ~500+ |
| Resources created | 1 | 2-5 | 15-30 |
| Validation | Basic | Comprehensive | Advanced |
| Dependencies | None | Within function | Multiple modules |
| Time to understand | 20 min | 45 min | 90 min |
| Best for learning | Basics | Patterns | Architecture |

---

## 🎓 Learning Outcomes

### After Easy Example
✅ Understand function structure  
✅ Read XR spec  
✅ Create a resource  
✅ Update XR status  
✅ Write basic tests  

### After Intermediate Example
✅ Create multiple resources  
✅ Handle dependencies  
✅ Validate inputs  
✅ Use factory pattern  
✅ Report errors properly  

### After Advanced Example
✅ Design modular functions  
✅ Perform calculations  
✅ Generate resources dynamically  
✅ Optimize performance  
✅ Handle complex dependencies  

---

## 🚀 Ready to Begin?

**Recommended Starting Point**: [GETTING_STARTED.md](GETTING_STARTED.md)

**Quick Reference**: [README.md](README.md)

**Jump to Examples**: [01-easy-configmap](examples/01-easy-configmap/) | [02-intermediate-s3](examples/02-intermediate-s3/) | [03-advanced-vpc](examples/03-advanced-vpc/)

---

**Happy Learning! 🎉**

For questions or contributions, please open an issue or pull request.

