# Example 1: Simple ConfigMap Generator (Easy)

## Overview

This is the **easiest** example to understand Crossplane functions. It creates a Kubernetes ConfigMap based on values from the Composite Resource (XR) spec.

### What You'll Learn

- ✅ Basic function structure
- ✅ Reading XR spec fields
- ✅ Creating a single Kubernetes resource
- ✅ Updating XR status
- ✅ Adding result messages
- ✅ Basic logging

### Use Case

Create a ConfigMap to store application configuration data that can be mounted in pods or used by other resources.

---

## How It Works

```
┌─────────────────────────────────────────────────┐
│  User Creates XR                                │
│  --------------------------------               │
│  spec:                                          │
│    configName: my-app-config                    │
│    data:                                        │
│      DATABASE_URL: postgres://...               │
│      API_KEY: secret123                         │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  Function Processes                             │
│  --------------------------------               │
│  1. Reads configName and data                   │
│  2. Creates ConfigMap resource                  │
│  3. Updates XR status                           │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  ConfigMap Created                              │
│  --------------------------------               │
│  apiVersion: v1                                 │
│  kind: ConfigMap                                │
│  metadata:                                      │
│    name: my-app-config                          │
│  data:                                          │
│    DATABASE_URL: postgres://...                 │
│    API_KEY: secret123                           │
└─────────────────────────────────────────────────┘
```

---

## Files in This Example

```
01-easy-configmap/
├── README.md                  # This file
├── function/
│   ├── __init__.py
│   └── fn.py                 # Main function logic
├── tests/
│   └── test_fn.py            # Unit tests
├── package/
│   └── crossplane.yaml       # Function metadata
├── examples/
│   ├── xrd.yaml              # Composite Resource Definition
│   ├── composition.yaml      # Composition using this function
│   ├── xr.yaml               # Example XR to test
│   └── functions.yaml        # Function configuration
├── Dockerfile                # Container build
├── pyproject.toml           # Python project config
└── requirements.txt         # Dependencies
```

---

## The Function Code Explained

Let's break down `function/fn.py` section by section:

### 1. Imports

```python
import grpc
from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1
```

- `grpc`: Handles gRPC communication (Crossplane uses gRPC)
- `logging`: SDK logging utilities
- `resource`: Helper functions for resource management
- `fnv1`: Protocol buffer definitions for requests/responses
- `grpcv1`: gRPC service definitions

### 2. Function Class

```python
class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """Creates a ConfigMap based on XR spec"""
    
    def __init__(self):
        self.log = logging.get_logger()
```

- Extends the gRPC servicer class
- Initializes a logger for debugging

### 3. Main Function Logic

```python
def RunFunction(
    self, 
    req: fnv1.RunFunctionRequest,
    _: grpc.ServicerContext
) -> fnv1.RunFunctionResponse:
```

This is called every time Crossplane needs to reconcile the XR.

**Input**: `RunFunctionRequest` containing:
- `req.observed.composite.resource` - The current XR state
- `req.desired.resources` - Resources desired by previous functions

**Output**: `RunFunctionResponse` containing:
- `rsp.desired.resources` - Resources this function wants to create
- `rsp.desired.composite.resource` - Updated XR (e.g., status)
- `rsp.results` - Messages/conditions to report

### 4. Reading XR Data

```python
# Get the observed composite resource
oxr = req.observed.composite.resource

# Extract spec parameters
spec = oxr.get("spec", {})
config_name = spec.get("configName", "default-config")
data = spec.get("data", {})
```

- Get the XR from the request
- Read spec fields with defaults

### 5. Creating Resources

```python
# Build the ConfigMap resource
configmap = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": config_name,
        "labels": {
            "app": "my-app",
            "managed-by": "crossplane"
        }
    },
    "data": data
}

# Add ConfigMap to desired state
resource.update(rsp.desired.resources["configmap"], configmap)
```

- Create a dictionary representing the Kubernetes resource
- Use `resource.update()` to add it to the response
- The key `"configmap"` is a unique identifier for this resource

### 6. Updating Status

```python
# Update XR status
status = {
    "configMapName": config_name,
    "ready": True
}
rsp.desired.composite.resource.update({"status": status})
```

Updates the XR's status field so users can see what was created.

### 7. Adding Results

```python
# Add success result
rsp.results.append(
    fnv1.Result(
        severity=fnv1.SEVERITY_NORMAL,
        message=f"ConfigMap {config_name} configured successfully"
    )
)
```

Results appear as Kubernetes conditions on the XR.

---

## Example XRD (Composite Resource Definition)

The XRD defines what fields users can specify:

```yaml
apiVersion: apiextensions.crossplane.io/v1
kind: CompositeResourceDefinition
metadata:
  name: xconfigs.example.com
spec:
  group: example.com
  names:
    kind: XConfig
    plural: xconfigs
  versions:
  - name: v1alpha1
    served: true
    referenceable: true
    schema:
      openAPIV3Schema:
        type: object
        properties:
          spec:
            type: object
            properties:
              configName:
                type: string
                description: Name of the ConfigMap to create
              data:
                type: object
                additionalProperties:
                  type: string
                description: Key-value pairs for ConfigMap data
            required:
            - configName
            - data
```

---

## Example XR (User Creates This)

```yaml
apiVersion: example.com/v1alpha1
kind: XConfig
metadata:
  name: my-app-config
spec:
  configName: production-config
  data:
    DATABASE_URL: "postgres://db.example.com:5432/myapp"
    API_KEY: "super-secret-key"
    LOG_LEVEL: "info"
    FEATURE_FLAGS: "new-ui,dark-mode"
```

---

## Testing

### Run Unit Tests

```bash
# Install dependencies
pip install -e .
pip install pytest

# Run tests
pytest tests/
```

### Test Locally with Crossplane CLI

```bash
# From this directory
crossplane beta render \
  examples/xr.yaml \
  examples/composition.yaml \
  examples/functions.yaml
```

Expected output shows the generated ConfigMap.

---

## Building & Deploying

### 1. Build Container

```bash
docker build . --tag=function-configmap:v1.0.0
```

### 2. Test Container

```bash
docker run --rm function-configmap:v1.0.0
```

### 3. Build Package

```bash
crossplane xpkg build \
  -f package \
  --embed-runtime-image=function-configmap:v1.0.0
```

### 4. Push to Registry

```bash
docker tag function-configmap:v1.0.0 myregistry/function-configmap:v1.0.0
docker push myregistry/function-configmap:v1.0.0
```

### 5. Install in Cluster

```yaml
apiVersion: pkg.crossplane.io/v1beta1
kind: Function
metadata:
  name: function-configmap
spec:
  package: myregistry/function-configmap:v1.0.0
```

---

## Common Modifications

### Add Validation

```python
# In RunFunction, before creating resources
if not config_name:
    rsp.results.append(
        fnv1.Result(
            severity=fnv1.SEVERITY_FATAL,
            message="configName is required"
        )
    )
    return rsp
```

### Add More Labels

```python
metadata = {
    "name": config_name,
    "labels": {
        "app": "my-app",
        "managed-by": "crossplane",
        "environment": spec.get("environment", "dev"),
        "version": "v1"
    }
}
```

### Add Annotations

```python
metadata = {
    "name": config_name,
    "annotations": {
        "description": "Generated by Crossplane function",
        "created-by": "function-configmap"
    }
}
```

---

## Debugging

### View Function Logs

```bash
# Get function pod
kubectl get pods -n crossplane-system -l pkg.crossplane.io/function=function-configmap

# View logs
kubectl logs -n crossplane-system <pod-name>
```

### Check XR Status

```bash
kubectl describe xconfig my-app-config
```

Look for:
- Conditions
- Events
- Status fields

### Check Created Resources

```bash
kubectl get configmap production-config -o yaml
```

---

## What's Next?

Once you understand this example, move to:

- **Example 2 (Intermediate)**: Multiple related resources with dependencies
- **Example 3 (Advanced)**: Dynamic resource generation with complex logic

---

## Key Takeaways

✅ Functions are Python classes that implement `RunFunction`  
✅ Read XR data from `req.observed.composite.resource`  
✅ Create resources as dictionaries and add with `resource.update()`  
✅ Update XR status for user visibility  
✅ Add results for conditions and messages  
✅ Use logging for debugging  

**You now understand the basics of Crossplane functions! 🎉**

