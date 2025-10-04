# Example 3: Dynamic VPC with Networking (Advanced)

## Overview

This **advanced** example demonstrates complex infrastructure creation with dynamic resource generation, CIDR calculations, and comprehensive networking setup.

### What You'll Learn

- ✅ Dynamic resource generation based on input
- ✅ CIDR block calculations and subnet splitting
- ✅ Complex resource interdependencies
- ✅ Using context for caching calculations
- ✅ Advanced error handling and validation
- ✅ Creating complete networking infrastructure
- ✅ Resource tagging strategies

### Use Case

Create a production-ready VPC with:
- Dynamically calculated subnet CIDRs
- Multiple subnets across availability zones
- Internet Gateway and NAT Gateways
- Route tables with proper routing
- Security groups with rules
- Network ACLs
- VPC Flow Logs

---

## How It Works

```
┌─────────────────────────────────────────────────────────┐
│  User Creates XR                                        │
│  ---------------------------------                      │
│  spec:                                                  │
│    vpcCidr: 10.0.0.0/16                                 │
│    availabilityZones: [us-east-1a, us-east-1b]          │
│    publicSubnets: 2                                     │
│    privateSubnets: 2                                    │
│    enableNatGateway: true                               │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  Function Processes                                     │
│  ---------------------------------                      │
│  1. Calculate subnet CIDRs (10.0.0.0/24, 10.0.1.0/24...) │
│  2. Create VPC                                          │
│  3. Create Internet Gateway                             │
│  4. Create Subnets (dynamic based on AZs)               │
│  5. Create NAT Gateways (one per AZ)                    │
│  6. Create Route Tables                                 │
│  7. Create Security Groups                              │
│  8. Link everything with references                     │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│  Resources Created (15-30 resources dynamically)        │
│  ---------------------------------                      │
│  ✓ 1 VPC                                                │
│  ✓ 1 Internet Gateway                                   │
│  ✓ 4 Subnets (2 public + 2 private)                     │
│  ✓ 2 NAT Gateways                                       │
│  ✓ 2 Elastic IPs                                        │
│  ✓ 4 Route Tables                                       │
│  ✓ 8 Route Table Associations                           │
│  ✓ 2 Security Groups                                    │
│  ✓ Multiple Security Group Rules                        │
└─────────────────────────────────────────────────────────┘
```

---

## Key Advanced Concepts

### 1. CIDR Calculation

Automatically split VPC CIDR into subnets:

```python
def calculate_subnet_cidrs(vpc_cidr: str, count: int) -> List[str]:
    """
    Split VPC CIDR into smaller subnets
    Example: 10.0.0.0/16 → [10.0.0.0/24, 10.0.1.0/24, ...]
    """
    import ipaddress
    
    network = ipaddress.ip_network(vpc_cidr)
    subnet_size = 24  # /24 gives 256 IPs per subnet
    
    subnets = list(network.subnets(new_prefix=subnet_size))
    return [str(subnet) for subnet in subnets[:count]]
```

### 2. Dynamic Resource Generation

Create resources based on user input:

```python
# Create one subnet per AZ
for i, az in enumerate(availability_zones):
    for subnet_type in ['public', 'private']:
        subnet_name = f"{vpc_name}-{subnet_type}-{i}"
        subnet_cidr = subnet_cidrs.pop(0)
        
        subnet = create_subnet(subnet_name, vpc_name, subnet_cidr, az)
        resource.update(rsp.desired.resources[subnet_name], subnet)
```

### 3. Context for Caching

Use context to store calculations:

```python
# Store CIDR calculations in context for other functions
ctx = struct_pb2.Struct()
ctx.update({
    "subnetCidrs": subnet_cidrs,
    "availabilityZones": availability_zones
})
rsp.context.update(ctx)
```

### 4. Complex Dependencies

Resources that depend on other resources:

```python
# NAT Gateway depends on Subnet and Elastic IP
nat_gateway = {
    "spec": {
        "forProvider": {
            "subnetIdRef": {
                "name": public_subnet_name
            },
            "allocationIdRef": {
                "name": eip_name
            }
        }
    }
}
```

---

## Example XR Schema

```yaml
apiVersion: example.com/v1alpha1
kind: XVPC
metadata:
  name: production-vpc
spec:
  # VPC Configuration
  vpcName: prod-vpc
  vpcCidr: 10.0.0.0/16
  region: us-east-1
  
  # Availability Zones
  availabilityZones:
  - us-east-1a
  - us-east-1b
  - us-east-1c
  
  # Subnet Configuration
  publicSubnetCount: 3   # One per AZ
  privateSubnetCount: 3  # One per AZ
  
  # Networking Options
  enableNatGateway: true
  singleNatGateway: false  # false = one per AZ (HA)
  enableDnsSupport: true
  enableDnsHostnames: true
  
  # Security
  defaultSecurityGroupRules:
  - type: ingress
    protocol: tcp
    fromPort: 443
    toPort: 443
    cidrBlocks: [0.0.0.0/0]
  - type: ingress
    protocol: tcp
    fromPort: 80
    toPort: 80
    cidrBlocks: [0.0.0.0/0]
  
  # Tags
  tags:
    Environment: production
    ManagedBy: crossplane
    Team: platform
```

---

## Function Architecture

### Helper Modules

The advanced function uses helper modules for organization:

```python
# function/cidr_calculator.py
class CIDRCalculator:
    """Handles IP address and CIDR calculations"""
    
    @staticmethod
    def split_cidr(vpc_cidr: str, subnet_count: int) -> List[str]:
        """Split VPC CIDR into subnets"""
        pass
    
    @staticmethod
    def validate_cidr(cidr: str) -> bool:
        """Validate CIDR format"""
        pass


# function/resource_factory.py
class AWSResourceFactory:
    """Factory for creating AWS resources"""
    
    @staticmethod
    def create_vpc(name: str, cidr: str, **kwargs) -> dict:
        """Create VPC resource"""
        pass
    
    @staticmethod
    def create_subnet(name: str, vpc_ref: str, cidr: str, az: str) -> dict:
        """Create Subnet resource"""
        pass
    
    # ... more factory methods


# function/fn.py
class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """Main function orchestrator"""
    
    def __init__(self):
        self.calculator = CIDRCalculator()
        self.factory = AWSResourceFactory()
    
    def RunFunction(self, req, _):
        # Use helper classes
        subnet_cidrs = self.calculator.split_cidr(vpc_cidr, subnet_count)
        vpc = self.factory.create_vpc(name, cidr)
```

---

## Resource Creation Flow

### 1. Validation Phase

```python
# Validate VPC CIDR
if not self.calculator.validate_cidr(vpc_cidr):
    return error_response("Invalid VPC CIDR")

# Validate subnet count
total_subnets = public_count + private_count
if total_subnets > len(self.calculator.split_cidr(vpc_cidr, 256)):
    return error_response("Too many subnets for VPC CIDR range")

# Validate AZ count matches subnets
if len(availability_zones) != public_count:
    return error_response("AZ count must match public subnet count")
```

### 2. Calculation Phase

```python
# Calculate all subnet CIDRs upfront
total_subnets = public_count + private_count
all_cidrs = self.calculator.split_cidr(vpc_cidr, total_subnets)

public_cidrs = all_cidrs[:public_count]
private_cidrs = all_cidrs[public_count:public_count + private_count]
```

### 3. Resource Creation Phase

```python
# Create in dependency order:
# 1. VPC (no dependencies)
# 2. Internet Gateway (depends on VPC)
# 3. Subnets (depend on VPC)
# 4. Elastic IPs (no dependencies)
# 5. NAT Gateways (depend on Subnets + EIPs)
# 6. Route Tables (depend on VPC)
# 7. Routes (depend on IGW/NAT)
# 8. Route Table Associations (depend on Subnets + Route Tables)
# 9. Security Groups (depend on VPC)
```

---

## Testing

### Unit Tests

```bash
cd examples/03-advanced-vpc
pip install -e .
pytest tests/ -v
```

### Test CIDR Calculations

```python
def test_cidr_splitting():
    calculator = CIDRCalculator()
    
    # Test basic split
    cidrs = calculator.split_cidr("10.0.0.0/16", 4)
    assert cidrs == [
        "10.0.0.0/24",
        "10.0.1.0/24",
        "10.0.2.0/24",
        "10.0.3.0/24"
    ]
```

### Integration Test

```bash
crossplane beta render \
  examples/xr.yaml \
  examples/composition.yaml \
  examples/functions.yaml \
  --verbose
```

---

## Advanced Patterns

### Pattern 1: Resource Naming Strategy

```python
class ResourceNamer:
    """Consistent resource naming"""
    
    def __init__(self, base_name: str):
        self.base_name = base_name
    
    def vpc(self) -> str:
        return f"{self.base_name}-vpc"
    
    def subnet(self, type: str, index: int) -> str:
        return f"{self.base_name}-subnet-{type}-{index}"
    
    def nat_gateway(self, az: str) -> str:
        return f"{self.base_name}-nat-{az}"
    
    def route_table(self, type: str, index: int) -> str:
        return f"{self.base_name}-rt-{type}-{index}"
```

### Pattern 2: Tagging Strategy

```python
def create_tags(base_tags: dict, resource_type: str, name: str) -> dict:
    """Create standardized tags"""
    tags = {
        **base_tags,
        "Name": name,
        "ResourceType": resource_type,
        "CreatedBy": "crossplane-function-vpc",
        "Timestamp": datetime.utcnow().isoformat()
    }
    return tags
```

### Pattern 3: Error Aggregation

```python
class ValidationError:
    def __init__(self):
        self.errors = []
    
    def add(self, field: str, message: str):
        self.errors.append(f"{field}: {message}")
    
    def has_errors(self) -> bool:
        return len(self.errors) > 0
    
    def to_results(self) -> List[fnv1.Result]:
        return [
            fnv1.Result(
                severity=fnv1.SEVERITY_FATAL,
                message=error
            )
            for error in self.errors
        ]
```

---

## Performance Considerations

### 1. Minimize Calculations

```python
# Cache expensive calculations
if "cidr_map" not in req.context:
    cidr_map = self._calculate_all_cidrs(spec)
    req.context["cidr_map"] = cidr_map
else:
    cidr_map = req.context["cidr_map"]
```

### 2. Batch Resource Creation

```python
# Create resources in batches
resources = []
for i in range(subnet_count):
    resources.append(create_subnet(...))

for name, resource_def in zip(resource_names, resources):
    resource.update(rsp.desired.resources[name], resource_def)
```

### 3. Avoid Redundant Validation

```python
# Validate once, use everywhere
@cache
def validate_and_parse_spec(spec: dict) -> ParsedSpec:
    """Validate and parse spec into typed object"""
    # Validation logic
    return ParsedSpec(...)
```

---

## Debugging Complex Functions

### 1. Detailed Logging

```python
self.log.info(f"Calculated {len(subnet_cidrs)} subnet CIDRs")
self.log.debug(f"Public CIDRs: {public_cidrs}")
self.log.debug(f"Private CIDRs: {private_cidrs}")

for i, (subnet_name, cidr) in enumerate(zip(subnet_names, cidrs)):
    self.log.info(f"Creating subnet {i+1}/{len(subnet_names)}: {subnet_name} ({cidr})")
```

### 2. Structured Status

```python
status = {
    "vpcId": vpc_name,
    "vpcCidr": vpc_cidr,
    "region": region,
    "subnets": {
        "public": [
            {"name": name, "cidr": cidr, "az": az}
            for name, cidr, az in zip(public_names, public_cidrs, azs)
        ],
        "private": [
            {"name": name, "cidr": cidr, "az": az}
            for name, cidr, az in zip(private_names, private_cidrs, azs)
        ]
    },
    "natGateways": nat_gateway_names,
    "resourceCounts": {
        "total": len(rsp.desired.resources),
        "subnets": subnet_count,
        "routeTables": route_table_count,
        "securityGroups": sg_count
    }
}
```

### 3. Validation Reports

```python
rsp.results.append(
    fnv1.Result(
        severity=fnv1.SEVERITY_NORMAL,
        message=f"VPC Configuration: {total_resources} resources, "
                f"{len(public_cidrs)} public subnets, "
                f"{len(private_cidrs)} private subnets"
    )
)
```

---

## What's Next?

After mastering this example:

- Study the source code in detail
- Modify to add more AWS resources
- Create your own complex infrastructure functions
- Contribute back to the community!

---

## Key Takeaways

✅ Use helper classes for complex logic  
✅ Calculate and validate before creating resources  
✅ Use context for caching between reconciliations  
✅ Create resources in dependency order  
✅ Implement comprehensive error handling  
✅ Use structured logging for debugging  
✅ Design for performance at scale  
✅ Provide detailed status information  

**You now understand advanced Crossplane function development! 🎉**

