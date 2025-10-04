# Example 05: Kubernetes Application Platform (Expert)

## Overview

This **expert-level** example demonstrates a complete Kubernetes application platform generator that creates all necessary resources for deploying applications including RBAC, networking, monitoring, and security policies.

### What You'll Learn

- ✅ Generating complete Kubernetes platforms
- ✅ RBAC creation (ServiceAccounts, Roles, RoleBindings)
- ✅ Network policies for security
- ✅ Resource quotas and limit ranges
- ✅ Pod security policies/standards
- ✅ Service monitoring (ServiceMonitor for Prometheus)
- ✅ Jinja2 templating for complex manifests
- ✅ ConfigMap and Secret management
- ✅ Ingress and service configuration
- ✅ Large-scale resource generation (50+ resources)

### Use Case

Deploy a complete Kubernetes application platform with:
- Namespace with all necessary resources
- RBAC for service accounts and users
- Network policies for pod-to-pod communication
- Resource quotas to prevent resource exhaustion
- Monitoring integration with Prometheus
- Ingress configuration for external access
- ConfigMaps and Secrets for configuration

---

## How It Works

```
┌──────────────────────────────────────────────────────────────────┐
│  User Creates XKubernetesPlatform                                │
│  ───────────────────────────────────────────────────────────────│
│  spec:                                                           │
│    applicationName: my-app                                       │
│    namespace: my-app-prod                                        │
│    replicas: 3                                                   │
│    image: myapp:v1.0.0                                           │
│    resources:                                                    │
│      requests: {cpu: 100m, memory: 128Mi}                        │
│      limits: {cpu: 500m, memory: 512Mi}                          │
│    ingress:                                                      │
│      enabled: true                                               │
│      host: myapp.example.com                                     │
│    monitoring:                                                   │
│      enabled: true                                               │
│      port: 8080                                                  │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│  Function Processing                                             │
│  ───────────────────────────────────────────────────────────────│
│  1. Create Namespace                                             │
│  2. Generate RBAC (ServiceAccount, Role, RoleBinding)            │
│  3. Create ResourceQuota and LimitRange                          │
│  4. Generate Deployment from template                            │
│  5. Create Service                                               │
│  6. Create Ingress (if enabled)                                  │
│  7. Generate NetworkPolicy                                       │
│  8. Create ServiceMonitor (if monitoring enabled)                │
│  9. Create ConfigMaps and Secrets                                │
│  10. Apply security policies                                     │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│  Resources Created (30-50 resources)                             │
│  ───────────────────────────────────────────────────────────────│
│  ✓ Namespace                                                     │
│  ✓ ServiceAccount                                                │
│  ✓ Role + RoleBinding                                            │
│  ✓ ResourceQuota                                                 │
│  ✓ LimitRange                                                    │
│  ✓ Deployment (from Jinja2 template)                             │
│  ✓ Service (ClusterIP + optional LoadBalancer)                   │
│  ✓ Ingress                                                       │
│  ✓ NetworkPolicy                                                 │
│  ✓ PodDisruptionBudget                                           │
│  ✓ HorizontalPodAutoscaler                                       │
│  ✓ ServiceMonitor (Prometheus)                                   │
│  ✓ ConfigMap(s)                                                  │
│  ✓ Secret(s)                                                     │
└──────────────────────────────────────────────────────────────────┘
```

---

## Key Features Demonstrated

### 1. Jinja2 Templating

```python
from jinja2 import Environment, FileSystemLoader

template_env = Environment(loader=FileSystemLoader('templates'))

# Render deployment
deployment_template = template_env.get_template('deployment.yaml.j2')
deployment_yaml = deployment_template.render(
    name=app_name,
    namespace=namespace,
    replicas=replicas,
    image=image,
    resources=resources
)

# Parse back to dict
deployment = yaml.safe_load(deployment_yaml)
```

### 2. RBAC Generation

```python
def create_rbac_resources(app_name: str, namespace: str) -> List[dict]:
    """Generate complete RBAC setup"""
    
    # ServiceAccount
    sa = {
        "apiVersion": "v1",
        "kind": "ServiceAccount",
        "metadata": {
            "name": app_name,
            "namespace": namespace
        }
    }
    
    # Role with necessary permissions
    role = {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "Role",
        "metadata": {
            "name": app_name,
            "namespace": namespace
        },
        "rules": [
            {
                "apiGroups": [""],
                "resources": ["configmaps", "secrets"],
                "verbs": ["get", "list", "watch"]
            }
        ]
    }
    
    # RoleBinding
    binding = {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "RoleBinding",
        "metadata": {
            "name": app_name,
            "namespace": namespace
        },
        "roleRef": {
            "apiGroup": "rbac.authorization.k8s.io",
            "kind": "Role",
            "name": app_name
        },
        "subjects": [{
            "kind": "ServiceAccount",
            "name": app_name,
            "namespace": namespace
        }]
    }
    
    return [sa, role, binding]
```

### 3. Network Policies

```python
def create_network_policy(app_name: str, namespace: str) -> dict:
    """Create network policy for pod-to-pod communication"""
    return {
        "apiVersion": "networking.k8s.io/v1",
        "kind": "NetworkPolicy",
        "metadata": {
            "name": f"{app_name}-netpol",
            "namespace": namespace
        },
        "spec": {
            "podSelector": {
                "matchLabels": {"app": app_name}
            },
            "policyTypes": ["Ingress", "Egress"],
            "ingress": [{
                "from": [
                    {"podSelector": {"matchLabels": {"app": app_name}}},
                    {"namespaceSelector": {"matchLabels": {"name": "ingress"}}}
                ],
                "ports": [{"protocol": "TCP", "port": 8080}]
            }],
            "egress": [{
                "to": [{"podSelector": {}}],
                "ports": [{"protocol": "TCP", "port": 443}]
            }]
        }
    }
```

### 4. Resource Quotas

```python
def create_resource_quota(namespace: str, quotas: dict) -> dict:
    """Create resource quota for namespace"""
    return {
        "apiVersion": "v1",
        "kind": "ResourceQuota",
        "metadata": {
            "name": "namespace-quota",
            "namespace": namespace
        },
        "spec": {
            "hard": {
                "requests.cpu": quotas.get("requestsCpu", "10"),
                "requests.memory": quotas.get("requestsMemory", "20Gi"),
                "limits.cpu": quotas.get("limitsCpu", "20"),
                "limits.memory": quotas.get("limitsMemory", "40Gi"),
                "persistentvolumeclaims": quotas.get("pvcs", "10"),
                "pods": quotas.get("pods", "50")
            }
        }
    }
```

### 5. ServiceMonitor for Prometheus

```python
def create_service_monitor(app_name: str, namespace: str, port: int) -> dict:
    """Create ServiceMonitor for Prometheus scraping"""
    return {
        "apiVersion": "monitoring.coreos.com/v1",
        "kind": "ServiceMonitor",
        "metadata": {
            "name": app_name,
            "namespace": namespace,
            "labels": {"app": app_name}
        },
        "spec": {
            "selector": {
                "matchLabels": {"app": app_name}
            },
            "endpoints": [{
                "port": "metrics",
                "interval": "30s",
                "path": "/metrics"
            }]
        }
    }
```

---

## File Structure

```
05-platform-k8s/
├── README.md
├── function/
│   ├── __init__.py
│   ├── __main__.py
│   ├── fn.py                      # Main orchestrator
│   ├── rbac_generator.py          # RBAC generation
│   ├── network_policy.py          # Network policies
│   ├── monitoring.py              # Monitoring resources
│   └── templates/                 # Jinja2 templates
│       ├── deployment.yaml.j2
│       ├── service.yaml.j2
│       └── ingress.yaml.j2
├── tests/
│   └── test_fn.py
├── examples/
│   ├── xrd.yaml
│   ├── composition.yaml
│   └── xr-simple-app.yaml
├── pyproject.toml
└── Dockerfile
```

---

## SDK Features Demonstrated

| Feature | Usage |
|---------|-------|
| **Large-scale Generation** | Create 30-50 resources dynamically |
| **Templating** | Jinja2 for complex manifests |
| **Validation** | Multi-level validation logic |
| **Resource Organization** | Logical grouping of resources |
| **Labels & Annotations** | Consistent labeling strategy |
| **Owner References** | Proper resource ownership |

---

## Example XR

```yaml
apiVersion: platform.example.com/v1alpha1
kind: XKubernetesPlatform
metadata:
  name: myapp-platform
spec:
  # Application configuration
  applicationName: myapp
  namespace: myapp-prod
  
  # Container configuration
  image: myregistry/myapp:v1.2.3
  replicas: 3
  
  # Resource requirements
  resources:
    requests:
      cpu: 100m
      memory: 128Mi
    limits:
      cpu: 500m
      memory: 512Mi
  
  # Networking
  service:
    type: ClusterIP
    port: 8080
    targetPort: 8080
  
  ingress:
    enabled: true
    host: myapp.example.com
    tls:
      enabled: true
      secretName: myapp-tls
  
  # Auto-scaling
  autoscaling:
    enabled: true
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilization: 70
  
  # Monitoring
  monitoring:
    enabled: true
    prometheusRule: true
    alerts:
    - name: HighErrorRate
      expr: rate(http_requests_total{code=~"5.."}[5m]) > 0.05
  
  # Security
  security:
    networkPolicy: true
    podSecurityStandard: restricted
    runAsNonRoot: true
  
  # Resource limits
  resourceQuota:
    enabled: true
    requests:
      cpu: "10"
      memory: "20Gi"
    limits:
      cpu: "20"
      memory: "40Gi"
  
  # Configuration
  configMaps:
  - name: app-config
    data:
      LOG_LEVEL: info
      FEATURE_FLAGS: new-ui,dark-mode
  
  secrets:
  - name: app-secrets
    stringData:
      API_KEY: secret-value
      DB_PASSWORD: secret-password
```

---

## Dependencies

Add to `pyproject.toml`:

```toml
dependencies = [
    "crossplane-function-sdk-python",
    "click",
    "jinja2>=3.0.0",
    "pyyaml>=6.0.0",
]
```

---

## Testing

```bash
cd examples/05-platform-k8s

# Run tests
hatch test

# Build Docker image
docker build -t function-k8s-platform:v1 .

# Test locally
crossplane beta render \
  examples/xr-simple-app.yaml \
  examples/composition.yaml \
  examples/functions.yaml
```

Expected output: 30-50 Kubernetes resources!

---

## What's Next?

After this example, explore:
- [Pipeline Examples](../pipelines/) - Multi-function compositions
- Create your own platform functions
- Contribute to the community

---

## Key Takeaways

✅ Generate complete Kubernetes platforms  
✅ Use Jinja2 for complex templating  
✅ Implement comprehensive RBAC  
✅ Create network policies for security  
✅ Set up monitoring with Prometheus  
✅ Manage resource quotas  
✅ Deploy production-ready applications  

**You now master all aspects of Crossplane function development! 🚀**

