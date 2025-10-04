# Example 04: Multi-Cloud Database Platform (Expert)

## Overview

This **expert-level** example demonstrates a production-ready database platform that supports multiple cloud providers (AWS RDS, Azure PostgreSQL, GCP Cloud SQL) with advanced features like secret management, connection pooling, backup configuration, and monitoring.

### What You'll Learn

- ✅ Multi-cloud resource abstraction
- ✅ External API integration (AWS Secrets Manager, Azure Key Vault)
- ✅ Secret management and injection
- ✅ Complex validation and business logic
- ✅ Error recovery and retry mechanisms
- ✅ Health checks and monitoring
- ✅ Connection string generation
- ✅ Resource state management
- ✅ Context caching for performance
- ✅ Advanced testing with mocks

### Use Case

Deploy a managed database across AWS, Azure, or GCP with:
- Automatic secret generation and storage
- Backup and retention policies
- Monitoring and alerting setup
- Connection pooling configuration
- Read replicas for high availability
- Encryption at rest and in transit
- Network security configuration

---

## How It Works

```
┌─────────────────────────────────────────────────────────┐
│  User Creates XDatabase                                 │
│  ----------------------------------------               │
│  spec:                                                  │
│    provider: aws                                        │
│    engine: postgresql                                   │
│    version: "15"                                        │
│    instanceClass: db.t3.medium                          │
│    storage: 100Gi                                       │
│    backup:                                              │
│      enabled: true                                      │
│      retentionDays: 7                                   │
│    monitoring:                                          │
│      enabled: true                                      │
│      alertEmail: ops@company.com                        │
│    secrets:                                             │
│      passwordSecretRef: db-master-password              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Function Processing Steps                              │
│  ----------------------------------------               │
│  1. Validate input (provider, engine, version)          │
│  2. Check provider availability                         │
│  3. Generate credentials if not provided                │
│  4. Store credentials in secret manager                 │
│  5. Create database instance                            │
│  6. Configure backup policies                           │
│  7. Setup monitoring and alerts                         │
│  8. Create connection pool configuration                │
│  9. Generate connection strings                         │
│  10. Update status with all details                     │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  Resources Created (15-20 resources)                    │
│  ----------------------------------------               │
│  AWS:                                                   │
│    ✓ RDS DBInstance                                     │
│    ✓ Secrets Manager Secret                            │
│    ✓ Security Group                                     │
│    ✓ Parameter Group                                    │
│    ✓ CloudWatch Alarms                                  │
│    ✓ SNS Topic for alerts                               │
│  Azure:                                                 │
│    ✓ PostgreSQL Server                                 │
│    ✓ Key Vault Secret                                   │
│    ✓ Firewall Rules                                     │
│    ✓ Diagnostic Settings                                │
│  GCP:                                                   │
│    ✓ Cloud SQL Instance                                 │
│    ✓ Secret Manager Secret                              │
│    ✓ Database                                           │
│    ✓ User                                               │
└─────────────────────────────────────────────────────────┘
```

---

## Key Features Demonstrated

### 1. Multi-Cloud Abstraction

```python
class DatabaseFactory:
    """Factory for creating provider-specific databases"""
    
    @staticmethod
    def create_database(provider: str, spec: dict) -> List[dict]:
        if provider == "aws":
            return AWSDatabase.create(spec)
        elif provider == "azure":
            return AzureDatabase.create(spec)
        elif provider == "gcp":
            return GCPDatabase.create(spec)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
```

### 2. Secret Management

```python
class SecretManager:
    """Manage secrets across cloud providers"""
    
    def generate_password(self) -> str:
        """Generate secure random password"""
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*()"
        return ''.join(secrets.choice(alphabet) for _ in range(32))
    
    def store_secret(self, provider: str, name: str, value: str) -> dict:
        """Store secret in provider-specific secret manager"""
        if provider == "aws":
            return self._store_aws_secret(name, value)
        # ... other providers
```

### 3. Connection String Generation

```python
def generate_connection_strings(db_config: dict) -> dict:
    """Generate connection strings for different clients"""
    return {
        "admin": f"postgresql://{admin_user}:{admin_pass}@{endpoint}:5432/{dbname}",
        "app": f"postgresql://{app_user}:{app_pass}@{endpoint}:5432/{dbname}",
        "readonly": f"postgresql://{ro_user}:{ro_pass}@{ro_endpoint}:5432/{dbname}",
        "pooled": f"postgresql://{app_user}:{app_pass}@{pooler}:6432/{dbname}",
    }
```

### 4. Error Recovery

```python
def create_database_with_retry(spec: dict, max_retries: int = 3) -> dict:
    """Create database with retry logic"""
    for attempt in range(max_retries):
        try:
            return create_database(spec)
        except ProviderError as e:
            if attempt == max_retries - 1:
                raise
            self.log.warning(f"Attempt {attempt + 1} failed: {e}. Retrying...")
            time.sleep(2 ** attempt)  # Exponential backoff
```

### 5. Context Caching

```python
def get_provider_capabilities(self, req, provider: str) -> dict:
    """Get provider capabilities with caching"""
    cache_key = f"capabilities_{provider}"
    
    # Check context cache
    if cache_key in req.context:
        self.log.debug("Using cached capabilities")
        return req.context[cache_key]
    
    # Fetch from API
    capabilities = self._fetch_capabilities(provider)
    
    # Store in context for next functions
    req.context[cache_key] = capabilities
    return capabilities
```

---

## File Structure

```
04-expert-database/
├── README.md                       # This file
├── function/
│   ├── __init__.py
│   ├── __main__.py                # CLI entry point
│   ├── fn.py                      # Main orchestrator
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── aws.py                 # AWS RDS logic
│   │   ├── azure.py               # Azure PostgreSQL logic
│   │   └── gcp.py                 # GCP Cloud SQL logic
│   ├── secrets.py                 # Secret management
│   ├── validators.py              # Input validation
│   ├── connection_strings.py      # Connection string generation
│   └── monitoring.py              # Monitoring setup
├── tests/
│   ├── test_fn.py
│   ├── test_aws.py
│   ├── test_azure.py
│   ├── test_gcp.py
│   ├── test_secrets.py
│   └── test_validators.py
├── examples/
│   ├── xrd.yaml
│   ├── composition.yaml
│   ├── xr-aws-rds.yaml
│   ├── xr-azure-postgresql.yaml
│   └── xr-gcp-cloudsql.yaml
├── pyproject.toml
└── Dockerfile
```

---

## SDK Features Demonstrated

| Feature | Usage in This Example |
|---------|----------------------|
| **Context** | Cache provider capabilities, API responses |
| **Results** | Different severities (NORMAL, WARNING, FATAL) |
| **Logging** | Structured logging with levels |
| **Resource Updates** | Create 15-20 resources dynamically |
| **Error Handling** | Try/catch with retry logic |
| **Validation** | Multi-layer validation (schema, business logic) |
| **Status Updates** | Comprehensive status with connection info |
| **Resource Dependencies** | Complex ref chains |

---

## Example XR Schemas

### AWS RDS

```yaml
apiVersion: database.example.com/v1alpha1
kind: XDatabase
metadata:
  name: production-db-aws
spec:
  provider: aws
  region: us-east-1
  
  engine: postgresql
  engineVersion: "15.3"
  instanceClass: db.r6g.xlarge
  
  storage:
    type: gp3
    size: 500
    iops: 12000
    encrypted: true
    
  networking:
    subnetIds:
    - subnet-abc123
    - subnet-def456
    securityGroupIds:
    - sg-xyz789
    publiclyAccessible: false
    
  backup:
    enabled: true
    retentionDays: 30
    preferredWindow: "03:00-04:00"
    
  maintenance:
    preferredWindow: "sun:04:00-sun:05:00"
    autoMinorVersionUpgrade: true
    
  monitoring:
    enabled: true
    enhancedMonitoring: true
    alertEmail: dba-team@company.com
    cpuThreshold: 80
    storageThreshold: 85
    
  secrets:
    masterPasswordSecretRef: db-master-password
    appPasswordSecretRef: db-app-password
    
  replication:
    enabled: true
    replicas: 2
    
  tags:
    Environment: production
    Team: platform
    CostCenter: engineering
```

### Azure PostgreSQL

```yaml
apiVersion: database.example.com/v1alpha1
kind: XDatabase
metadata:
  name: production-db-azure
spec:
  provider: azure
  location: eastus
  
  engine: postgresql
  engineVersion: "15"
  sku:
    tier: GeneralPurpose
    name: Standard_D4s_v3
    
  storage:
    size: 512
    autoGrow: true
    
  networking:
    vnetId: /subscriptions/.../vnet-prod
    subnetId: /subscriptions/.../subnet-db
    privateLinkEnabled: true
    
  backup:
    enabled: true
    retentionDays: 35
    geoRedundant: true
    
  highAvailability:
    enabled: true
    mode: ZoneRedundant
    
  monitoring:
    diagnosticsEnabled: true
    metricsEnabled: true
    
  secrets:
    keyVaultId: /subscriptions/.../kv-prod
```

---

## Advanced Patterns

### Pattern 1: Provider Strategy

```python
class DatabaseProvider(ABC):
    """Abstract base for database providers"""
    
    @abstractmethod
    def create_instance(self, spec: dict) -> dict:
        pass
    
    @abstractmethod
    def create_security_rules(self, spec: dict) -> List[dict]:
        pass
    
    @abstractmethod
    def setup_monitoring(self, spec: dict) -> List[dict]:
        pass

class AWSProvider(DatabaseProvider):
    def create_instance(self, spec: dict) -> dict:
        return {
            "apiVersion": "rds.aws.upbound.io/v1beta1",
            "kind": "Instance",
            # ... AWS-specific config
        }
```

### Pattern 2: Resource Builder

```python
class ResourceBuilder:
    """Fluent builder for database resources"""
    
    def __init__(self):
        self.resources = []
    
    def with_instance(self, config):
        self.resources.append(self._build_instance(config))
        return self
    
    def with_backup(self, config):
        self.resources.append(self._build_backup(config))
        return self
    
    def with_monitoring(self, config):
        self.resources.extend(self._build_monitoring(config))
        return self
    
    def build(self) -> List[dict]:
        return self.resources
```

### Pattern 3: Validation Chain

```python
class ValidationChain:
    """Chain of responsibility for validation"""
    
    def __init__(self):
        self.validators = []
    
    def add(self, validator: Callable) -> 'ValidationChain':
        self.validators.append(validator)
        return self
    
    def validate(self, spec: dict) -> List[str]:
        errors = []
        for validator in self.validators:
            errors.extend(validator(spec))
        return errors

# Usage
errors = (ValidationChain()
    .add(validate_provider)
    .add(validate_engine)
    .add(validate_storage)
    .add(validate_networking)
    .validate(spec))
```

---

## Testing

### Run Unit Tests

```bash
cd examples/04-expert-database

# Run all tests
hatch test

# Run specific test file
hatch test tests/test_aws.py

# Run with coverage
hatch run test-cov
```

### Mock External APIs

```python
@patch('function.providers.aws.boto3.client')
def test_creates_rds_instance(mock_boto):
    """Test RDS creation with mocked AWS API"""
    mock_boto.return_value.create_db_instance.return_value = {
        'DBInstance': {'DBInstanceIdentifier': 'test-db'}
    }
    
    result = create_aws_database(spec)
    
    assert result['instanceId'] == 'test-db'
    mock_boto.return_value.create_db_instance.assert_called_once()
```

---

## Performance Considerations

### 1. Context Caching

```python
# Cache expensive API calls
if "instance_types" not in req.context:
    req.context["instance_types"] = fetch_instance_types()
```

### 2. Parallel Resource Creation

```python
# Resources without dependencies can be created in parallel
# Crossplane handles this automatically
```

### 3. Lazy Evaluation

```python
# Only fetch what's needed
if monitoring_enabled:
    monitoring_resources = create_monitoring()
```

---

## Security Best Practices

1. **Never log secrets**
   ```python
   self.log.info(f"Creating database for user: {username}")
   # DON'T: self.log.info(f"Password: {password}")
   ```

2. **Use secret references**
   ```python
   # Reference existing secrets, don't hardcode
   spec["masterPasswordSecretRef"]
   ```

3. **Validate all inputs**
   ```python
   if not is_valid_engine_version(version):
       raise ValueError("Invalid engine version")
   ```

4. **Use least privilege**
   ```python
   # Create app user with limited permissions
   # Don't use master credentials for apps
   ```

---

## Deployment

### Build and Push

```bash
# Build image
docker build -t function-database:v1.0.0 .

# Push to registry
docker tag function-database:v1.0.0 myregistry/function-database:v1.0.0
docker push myregistry/function-database:v1.0.0
```

### Install in Cluster

```yaml
apiVersion: pkg.crossplane.io/v1beta1
kind: Function
metadata:
  name: function-database
spec:
  package: myregistry/function-database:v1.0.0
```

---

## What's Next?

After mastering this example:
- Study [Example 05: Kubernetes Platform](../05-platform-k8s/)
- Review [Pipeline Examples](../pipelines/)
- Build your own multi-cloud functions

---

## Key Takeaways

✅ Multi-cloud abstraction with strategy pattern  
✅ Secret management across providers  
✅ Complex validation and error handling  
✅ Context caching for performance  
✅ Retry logic and resilience  
✅ Comprehensive testing with mocks  
✅ Production-ready code quality  

**You now understand expert-level Crossplane function development! 🚀**

