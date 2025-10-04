# Pipeline 01: Two-Stage Pipeline (Validate → Create)

## Overview

This example demonstrates a **two-stage pipeline** where the first function validates inputs and the second function creates resources based on validated data. This pattern is essential for:
- Input validation before resource creation
- Quota checking
- Policy enforcement
- Cost estimation

### Pipeline Flow

```
┌───────────────────────────────────────────────────────────┐
│  User Creates XR                                          │
│  spec:                                                    │
│    resourceType: database                                 │
│    size: large                                            │
│    region: us-east-1                                      │
└─────────────────┬─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  Stage 1: Validate Function                             │
│  ─────────────────────────────────────────────────────  │
│  • Validates resourceType is allowed                    │
│  • Checks size against quotas                           │
│  • Verifies region availability                         │
│  • Stores validation result in context                  │
│  • Returns FATAL if validation fails                    │
└─────────────────┬─────────────────────────────────────────┘
                  │
                  ▼ (context: {validated: true, config: {...}})
┌─────────────────────────────────────────────────────────┐
│  Stage 2: Create Function                               │
│  ─────────────────────────────────────────────────────  │
│  • Reads validation from context                        │
│  • Only creates if validated: true                      │
│  • Uses config from context                             │
│  • Creates resources                                    │
└─────────────────┬─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│  Resources Created                                       │
│  Only if validation passed                              │
└──────────────────────────────────────────────────────────┘
```

## Key Features

### 1. Context Passing

**Function 1 (Validate)** stores data:
```python
# Store validation result in context
ctx = struct_pb2.Struct()
ctx.update({
    "validated": True,
    "validationDetails": {
        "resourceType": resource_type,
        "approvedSize": size,
        "region": region
    }
})
rsp.context.update(ctx)
```

**Function 2 (Create)** reads context:
```python
# Read validation from context
ctx = req.context
if not ctx.get("validated", False):
    # Don't create anything if not validated
    rsp.results.append(
        fnv1.Result(
            severity=fnv1.SEVERITY_FATAL,
            message="Resources not validated"
        )
    )
    return rsp

# Use validated config
config = ctx.get("validationDetails", {})
```

### 2. Early Failure

If validation fails, Function 1 returns FATAL severity, stopping the pipeline:
```python
if not is_valid:
    rsp.results.append(
        fnv1.Result(
            severity=fnv1.SEVERITY_FATAL,  # Stops pipeline
            message="Validation failed: ..."
        )
    )
    return rsp
```

## Files Structure

```
01-two-stage/
├── README.md                           # This file
├── functions/
│   ├── validate/                       # Function 1
│   │   ├── function/
│   │   │   ├── __init__.py
│   │   │   ├── __main__.py
│   │   │   └── fn.py                  # Validation logic
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   └── create/                         # Function 2
│       ├── function/
│       │   ├── __init__.py
│       │   ├── __main__.py
│       │   └── fn.py                  # Creation logic
│       ├── pyproject.toml
│       └── Dockerfile
└── examples/
    ├── xrd.yaml                        # XR definition
    ├── composition.yaml                # 2-stage pipeline
    ├── xr-valid.yaml                   # Valid input example
    ├── xr-invalid.yaml                 # Invalid input example
    └── functions.yaml                  # Both functions
```

## Composition Definition

```yaml
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: two-stage-pipeline
spec:
  mode: Pipeline                         # Enable pipeline mode
  
  pipeline:
  - step: validate-input                 # Stage 1
    functionRef:
      name: function-validate
    # No input needed - reads from XR
    
  - step: create-resources               # Stage 2
    functionRef:
      name: function-create
    # Reads validation from context
```

## Testing

### Build Functions

```bash
cd functions/validate
docker build -t function-validate:v1 .

cd ../create
docker build -t function-create:v1 .
```

### Test with Valid Input

```bash
cd ../../
crossplane beta render \
  examples/xr-valid.yaml \
  examples/composition.yaml \
  examples/functions.yaml
```

Expected: Resources created successfully

### Test with Invalid Input

```bash
crossplane beta render \
  examples/xr-invalid.yaml \
  examples/composition.yaml \
  examples/functions.yaml
```

Expected: Validation error, no resources created

## Use Cases

1. **Cost Control**: Validate costs before provisioning
2. **Policy Enforcement**: Check compliance before creation
3. **Quota Management**: Verify quotas aren't exceeded
4. **Security Validation**: Ensure security requirements met
5. **Dependency Checking**: Verify prerequisites exist

## What You Learn

✅ How to create multi-function pipelines  
✅ Context passing between functions  
✅ Early pipeline termination with FATAL  
✅ Validation patterns  
✅ Function composition  

**Next**: [Pipeline 02: Three-Stage](../02-three-stage/) - More complex transformations

