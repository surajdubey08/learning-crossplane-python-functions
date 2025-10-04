# Example 2: S3 Bucket with Policies (Intermediate)

## Overview

This **intermediate** example demonstrates how to create multiple related resources with dependencies. It creates a complete S3 bucket setup including bucket policies, versioning, and lifecycle rules.

### What You'll Learn

- ✅ Creating multiple related resources
- ✅ Handling resource dependencies
- ✅ Conditional resource creation
- ✅ Input validation and error handling
- ✅ Working with complex resource configurations
- ✅ Using resource references

### Use Case

Create a production-ready S3 bucket with:
- Access policies
- Versioning for data protection
- Lifecycle rules for cost optimization
- Encryption configuration
- Public access blocking

---

## How It Works

```
┌──────────────────────────────────────────────────────┐
│  User Creates XR                                     │
│  ----------------------------------                  │
│  spec:                                               │
│    bucketName: my-data-bucket                        │
│    region: us-east-1                                 │
│    versioning: true                                  │
│    publicAccess: false                               │
│    lifecycleRules:                                   │
│      - transition: GLACIER after 90 days             │
│      - expiration: 365 days                          │
└───────────────────┬──────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────┐
│  Function Processes                                  │
│  ----------------------------------                  │
│  1. Validates inputs (bucket name, region)           │
│  2. Creates S3 Bucket                                │
│  3. Creates BucketVersioning (if enabled)            │
│  4. Creates BucketLifecycleConfiguration             │
│  5. Creates BucketPublicAccessBlock                  │
│  6. Creates BucketPolicy (if specified)              │
│  7. Links resources with references                  │
└───────────────────┬──────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────┐
│  Resources Created                                   │
│  ----------------------------------                  │
│  ✓ S3 Bucket                                         │
│  ✓ BucketVersioning                                  │
│  ✓ BucketLifecycleConfiguration                      │
│  ✓ BucketPublicAccessBlock                           │
│  ✓ BucketPolicy                                      │
└──────────────────────────────────────────────────────┘
```

---

## Key Concepts Demonstrated

### 1. Multiple Related Resources

Creating several resources that work together:

```python
# Create bucket
resource.update(rsp.desired.resources["bucket"], bucket)

# Create versioning (depends on bucket)
resource.update(rsp.desired.resources["versioning"], versioning_config)

# Create lifecycle (depends on bucket)
resource.update(rsp.desired.resources["lifecycle"], lifecycle_config)
```

### 2. Resource References

Linking resources together:

```python
# Versioning references the bucket
"spec": {
    "forProvider": {
        "bucketRef": {
            "name": bucket_name  # Reference by name
        }
    }
}
```

### 3. Conditional Creation

Only create resources when needed:

```python
# Only create versioning if enabled
if spec.get("versioning", False):
    versioning_config = create_versioning_config(bucket_name)
    resource.update(rsp.desired.resources["versioning"], versioning_config)
```

### 4. Input Validation

Validate user inputs before processing:

```python
# Validate bucket name
if not is_valid_bucket_name(bucket_name):
    rsp.results.append(
        fnv1.Result(
            severity=fnv1.SEVERITY_FATAL,
            message=f"Invalid bucket name: {bucket_name}"
        )
    )
    return rsp
```

---

## The Function Code Explained

### Resource Factory Functions

The function uses helper functions to create resources:

```python
def create_bucket(name: str, region: str) -> dict:
    """Factory function for S3 bucket"""
    return {
        "apiVersion": "s3.aws.upbound.io/v1beta1",
        "kind": "Bucket",
        "metadata": {"name": name},
        "spec": {"forProvider": {"region": region}}
    }

def create_versioning_config(bucket_name: str) -> dict:
    """Factory function for bucket versioning"""
    return {
        "apiVersion": "s3.aws.upbound.io/v1beta1",
        "kind": "BucketVersioningV2",
        "metadata": {"name": f"{bucket_name}-versioning"},
        "spec": {
            "forProvider": {
                "bucketRef": {"name": bucket_name},
                "versioningConfiguration": [{
                    "status": "Enabled"
                }]
            }
        }
    }
```

### Lifecycle Rules Handling

Process complex lifecycle configurations:

```python
def create_lifecycle_rules(rules: list) -> list:
    """Convert user-friendly rules to AWS format"""
    aws_rules = []
    
    for i, rule in enumerate(rules):
        aws_rule = {
            "id": f"rule-{i}",
            "status": "Enabled"
        }
        
        # Handle transitions (move to cheaper storage)
        if "transition" in rule:
            aws_rule["transitions"] = [{
                "days": rule["transitionDays"],
                "storageClass": rule["storageClass"]
            }]
        
        # Handle expiration (delete old objects)
        if "expirationDays" in rule:
            aws_rule["expiration"] = [{
                "days": rule["expirationDays"]
            }]
        
        aws_rules.append(aws_rule)
    
    return aws_rules
```

---

## Example XR Schema

```yaml
apiVersion: example.com/v1alpha1
kind: XS3Bucket
metadata:
  name: my-data-bucket
spec:
  # Required fields
  bucketName: company-data-prod
  region: us-east-1
  
  # Optional: Enable versioning (default: false)
  versioning: true
  
  # Optional: Block public access (default: true)
  blockPublicAccess: true
  
  # Optional: Lifecycle rules
  lifecycleRules:
  - name: archive-old-data
    transitionDays: 90
    storageClass: GLACIER
  - name: delete-very-old-data
    expirationDays: 365
  
  # Optional: Bucket policy (JSON string)
  policy: |
    {
      "Version": "2012-10-17",
      "Statement": [{
        "Sid": "AllowAppRole",
        "Effect": "Allow",
        "Principal": {
          "AWS": "arn:aws:iam::123456789012:role/app-role"
        },
        "Action": ["s3:GetObject"],
        "Resource": "arn:aws:s3:::company-data-prod/*"
      }]
    }
  
  # Optional: Tags
  tags:
    Environment: production
    Team: platform
    CostCenter: engineering
```

---

## Testing

### Run Unit Tests

```bash
cd examples/02-intermediate-s3

# Install dependencies
pip install -e .
pip install pytest

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=function --cov-report=html
```

### Test Locally

```bash
# Render with crossplane CLI
crossplane beta render \
  examples/xr.yaml \
  examples/composition.yaml \
  examples/functions.yaml \
  --verbose
```

Expected output shows all resources (bucket, versioning, lifecycle, etc.)

---

## Common Patterns

### Pattern 1: Resource Naming Convention

```python
# Use consistent naming for related resources
bucket_name = spec["bucketName"]
versioning_name = f"{bucket_name}-versioning"
lifecycle_name = f"{bucket_name}-lifecycle"
policy_name = f"{bucket_name}-policy"
```

### Pattern 2: Error Collection

```python
# Collect all errors before returning
errors = []

if not bucket_name:
    errors.append("bucketName is required")

if not region:
    errors.append("region is required")

if errors:
    for error in errors:
        rsp.results.append(
            fnv1.Result(
                severity=fnv1.SEVERITY_FATAL,
                message=error
            )
        )
    return rsp
```

### Pattern 3: Resource Status Tracking

```python
# Track what was created in XR status
status = {
    "bucketName": bucket_name,
    "bucketArn": f"arn:aws:s3:::{bucket_name}",
    "region": region,
    "versioningEnabled": versioning_enabled,
    "resourcesCreated": {
        "bucket": True,
        "versioning": versioning_enabled,
        "lifecycle": lifecycle_enabled,
        "publicAccessBlock": True,
        "policy": policy_enabled
    },
    "endpoint": f"https://{bucket_name}.s3.{region}.amazonaws.com"
}
rsp.desired.composite.resource.update({"status": status})
```

---

## Validation Rules

The function validates:

1. **Bucket Name**:
   - 3-63 characters
   - Lowercase letters, numbers, hyphens
   - Must start/end with letter or number
   - No consecutive hyphens

2. **Region**:
   - Must be valid AWS region
   - Examples: us-east-1, eu-west-1, ap-south-1

3. **Lifecycle Rules**:
   - transitionDays must be positive
   - expirationDays must be greater than transitionDays
   - storageClass must be valid (GLACIER, DEEP_ARCHIVE, etc.)

4. **Policy**:
   - Must be valid JSON
   - Must conform to AWS IAM policy schema

---

## Building & Deployment

### Build Container

```bash
cd examples/02-intermediate-s3
docker build . --tag=function-s3:v1.0.0
```

### Test Container

```bash
docker run --rm function-s3:v1.0.0
```

### Build Package

```bash
crossplane xpkg build \
  -f package \
  --embed-runtime-image=function-s3:v1.0.0 \
  --output=function-s3.xpkg
```

### Push to Registry

```bash
docker tag function-s3:v1.0.0 myregistry/function-s3:v1.0.0
docker push myregistry/function-s3:v1.0.0
```

---

## Debugging

### Common Issues

**Issue**: Bucket versioning not created

**Solution**: Check that `versioning: true` in XR spec

**Issue**: Lifecycle rules not working

**Solution**: Verify transition days < expiration days

**Issue**: Policy rejected by AWS

**Solution**: Validate JSON syntax and IAM policy format

### View Function Logs

```bash
kubectl logs -n crossplane-system \
  -l pkg.crossplane.io/function=function-s3 \
  --tail=100 -f
```

### Check Resource Status

```bash
# Check the XR
kubectl describe xs3bucket my-data-bucket

# Check individual managed resources
kubectl get bucket,bucketversioning,bucketlifecycle \
  -l crossplane.io/composite=my-data-bucket
```

---

## Extending the Function

### Add Encryption

```python
def create_bucket_encryption(bucket_name: str, kms_key_id: str) -> dict:
    return {
        "apiVersion": "s3.aws.upbound.io/v1beta1",
        "kind": "BucketServerSideEncryptionConfiguration",
        "metadata": {"name": f"{bucket_name}-encryption"},
        "spec": {
            "forProvider": {
                "bucketRef": {"name": bucket_name},
                "rule": [{
                    "applyServerSideEncryptionByDefault": [{
                        "sseAlgorithm": "aws:kms",
                        "kmsMasterKeyId": kms_key_id
                    }]
                }]
            }
        }
    }
```

### Add CORS Configuration

```python
def create_bucket_cors(bucket_name: str, allowed_origins: list) -> dict:
    return {
        "apiVersion": "s3.aws.upbound.io/v1beta1",
        "kind": "BucketCorsConfiguration",
        "metadata": {"name": f"{bucket_name}-cors"},
        "spec": {
            "forProvider": {
                "bucketRef": {"name": bucket_name},
                "corsRule": [{
                    "allowedHeaders": ["*"],
                    "allowedMethods": ["GET", "HEAD"],
                    "allowedOrigins": allowed_origins,
                    "exposeHeaders": ["ETag"],
                    "maxAgeSeconds": 3000
                }]
            }
        }
    }
```

---

## What's Next?

Once you understand this example, move to:

- **Example 3 (Advanced)**: Dynamic VPC with complex networking and calculations

---

## Key Takeaways

✅ Use factory functions to create resources  
✅ Validate inputs thoroughly before processing  
✅ Use resource references to link related resources  
✅ Implement conditional resource creation  
✅ Collect and report all errors  
✅ Track created resources in XR status  
✅ Use consistent naming conventions  

**You now understand how to create multi-resource functions! 🚀**

