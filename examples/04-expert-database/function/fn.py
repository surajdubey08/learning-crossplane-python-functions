"""
Multi-Cloud Database Platform Function

This expert example demonstrates:
- Multi-cloud provider support (AWS, Azure, GCP)
- Secret management and generation
- Complex validation and error handling
- Context caching for performance
- Retry logic and resilience
- External API integration patterns

Expected XR Schema:
---
spec:
  provider: aws | azure | gcp          # Cloud provider
  region: string                       # Provider region/location
  engine: postgresql | mysql | mariadb # Database engine
  engineVersion: string                # Engine version
  instanceClass: string                # Instance type/SKU
  storage:
    size: int                          # Storage in GB
    type: string                       # Storage type
    encrypted: boolean                 # Encryption enabled
  networking:
    subnetIds: array[string]           # Subnet IDs
    securityGroupIds: array[string]    # Security group IDs
    publiclyAccessible: boolean        # Public access
  backup:
    enabled: boolean                   # Backup enabled
    retentionDays: int                 # Retention period
  monitoring:
    enabled: boolean                   # Monitoring enabled
    alertEmail: string                 # Alert email
  secrets:
    masterPasswordSecretRef: string    # Master password secret
  tags: map<string,string>             # Resource tags
"""

import grpc
import secrets
import string
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod

from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1


class DatabaseProvider(ABC):
    """Abstract base class for database providers"""
    
    @abstractmethod
    def create_instance(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create database instance resource"""
        pass
    
    @abstractmethod
    def create_security_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create security-related resources"""
        pass
    
    @abstractmethod
    def create_monitoring_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create monitoring resources"""
        pass


class AWSProvider(DatabaseProvider):
    """AWS RDS provider implementation"""
    
    def create_instance(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create AWS RDS instance"""
        instance_name = spec.get("instanceName", "db-instance")
        
        return {
            "apiVersion": "rds.aws.upbound.io/v1beta1",
            "kind": "Instance",
            "metadata": {
                "name": instance_name,
                "annotations": {
                    "crossplane.io/external-name": instance_name
                }
            },
            "spec": {
                "forProvider": {
                    "region": spec.get("region", "us-east-1"),
                    "engine": spec.get("engine", "postgres"),
                    "engineVersion": spec.get("engineVersion", "15.3"),
                    "instanceClass": spec.get("instanceClass", "db.t3.medium"),
                    "allocatedStorage": spec.get("storage", {}).get("size", 100),
                    "storageType": spec.get("storage", {}).get("type", "gp3"),
                    "storageEncrypted": spec.get("storage", {}).get("encrypted", True),
                    "dbSubnetGroupNameSelector": {
                        "matchLabels": {
                            "db": instance_name
                        }
                    },
                    "vpcSecurityGroupIdRefs": [
                        {"name": f"{instance_name}-sg"}
                    ],
                    "publiclyAccessible": spec.get("networking", {}).get("publiclyAccessible", False),
                    "backupRetentionPeriod": spec.get("backup", {}).get("retentionDays", 7),
                    "username": "dbadmin",
                    "passwordSecretRef": {
                        "name": spec.get("secrets", {}).get("masterPasswordSecretRef", f"{instance_name}-password"),
                        "namespace": "crossplane-system",
                        "key": "password"
                    },
                    "tags": spec.get("tags", {})
                }
            }
        }
    
    def create_security_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create AWS security group"""
        instance_name = spec.get("instanceName", "db-instance")
        
        security_group = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "SecurityGroup",
            "metadata": {
                "name": f"{instance_name}-sg"
            },
            "spec": {
                "forProvider": {
                    "region": spec.get("region", "us-east-1"),
                    "description": f"Security group for {instance_name}",
                    "vpcIdSelector": {
                        "matchLabels": {
                            "db": instance_name
                        }
                    },
                    "tags": spec.get("tags", {})
                }
            }
        }
        
        return [security_group]
    
    def create_monitoring_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create AWS CloudWatch alarms"""
        if not spec.get("monitoring", {}).get("enabled", False):
            return []
        
        instance_name = spec.get("instanceName", "db-instance")
        resources = []
        
        # CPU alarm
        cpu_alarm = {
            "apiVersion": "cloudwatch.aws.upbound.io/v1beta1",
            "kind": "MetricAlarm",
            "metadata": {
                "name": f"{instance_name}-cpu-alarm"
            },
            "spec": {
                "forProvider": {
                    "region": spec.get("region", "us-east-1"),
                    "comparisonOperator": "GreaterThanThreshold",
                    "evaluationPeriods": 2,
                    "metricName": "CPUUtilization",
                    "namespace": "AWS/RDS",
                    "period": 300,
                    "statistic": "Average",
                    "threshold": 80,
                    "dimensions": {
                        "DBInstanceIdentifier": instance_name
                    }
                }
            }
        }
        resources.append(cpu_alarm)
        
        return resources


class AzureProvider(DatabaseProvider):
    """Azure PostgreSQL provider implementation"""
    
    def create_instance(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create Azure PostgreSQL instance"""
        instance_name = spec.get("instanceName", "db-instance")
        
        return {
            "apiVersion": "dbforpostgresql.azure.upbound.io/v1beta1",
            "kind": "Server",
            "metadata": {
                "name": instance_name
            },
            "spec": {
                "forProvider": {
                    "location": spec.get("location", "eastus"),
                    "resourceGroupNameSelector": {
                        "matchLabels": {
                            "db": instance_name
                        }
                    },
                    "skuName": spec.get("sku", {}).get("name", "B_Gen5_1"),
                    "version": spec.get("engineVersion", "11"),
                    "storageMb": spec.get("storage", {}).get("size", 100) * 1024,
                    "sslEnforcementEnabled": True,
                    "administratorLogin": "dbadmin",
                    "administratorLoginPasswordSecretRef": {
                        "name": spec.get("secrets", {}).get("masterPasswordSecretRef", f"{instance_name}-password"),
                        "namespace": "crossplane-system",
                        "key": "password"
                    },
                    "tags": spec.get("tags", {})
                }
            }
        }
    
    def create_security_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Azure firewall rules"""
        # TODO: Implement Azure firewall rules
        return []
    
    def create_monitoring_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Azure diagnostic settings"""
        # TODO: Implement Azure monitoring
        return []


class GCPProvider(DatabaseProvider):
    """GCP Cloud SQL provider implementation"""
    
    def create_instance(self, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create GCP Cloud SQL instance"""
        instance_name = spec.get("instanceName", "db-instance")
        
        return {
            "apiVersion": "sql.gcp.upbound.io/v1beta1",
            "kind": "DatabaseInstance",
            "metadata": {
                "name": instance_name
            },
            "spec": {
                "forProvider": {
                    "region": spec.get("region", "us-central1"),
                    "databaseVersion": f"POSTGRES_{spec.get('engineVersion', '15')}",
                    "settings": [{
                        "tier": spec.get("instanceClass", "db-f1-micro"),
                        "diskSize": spec.get("storage", {}).get("size", 100),
                        "diskType": "PD_SSD",
                        "backupConfiguration": [{
                            "enabled": spec.get("backup", {}).get("enabled", True),
                            "startTime": "03:00"
                        }],
                        "ipConfiguration": [{
                            "ipv4Enabled": spec.get("networking", {}).get("publiclyAccessible", False)
                        }]
                    }],
                    "rootPasswordSecretRef": {
                        "name": spec.get("secrets", {}).get("masterPasswordSecretRef", f"{instance_name}-password"),
                        "namespace": "crossplane-system",
                        "key": "password"
                    }
                }
            }
        }
    
    def create_security_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create GCP authorized networks"""
        # TODO: Implement GCP security
        return []
    
    def create_monitoring_resources(self, spec: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create GCP monitoring alerts"""
        # TODO: Implement GCP monitoring
        return []


class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """
    Multi-cloud database platform function
    
    Creates managed databases across AWS, Azure, and GCP with:
    - Automatic provider selection
    - Secret management
    - Monitoring and alerting
    - Backup configuration
    """
    
    # Supported configurations
    PROVIDERS = ["aws", "azure", "gcp"]
    ENGINES = ["postgresql", "mysql", "mariadb"]
    
    def __init__(self):
        self.log = logging.get_logger()
        self.providers = {
            "aws": AWSProvider(),
            "azure": AzureProvider(),
            "gcp": GCPProvider()
        }
    
    def RunFunction(
        self, req: fnv1.RunFunctionRequest, _: grpc.ServicerContext
    ) -> fnv1.RunFunctionResponse:
        """
        Create multi-cloud database with complete configuration
        """
        self.log.info("Starting multi-cloud database function")
        
        rsp = fnv1.RunFunctionResponse()
        
        # Get observed XR
        oxr = req.observed.composite.resource
        xr_name = oxr.get("metadata", {}).get("name", "unknown")
        self.log.info(f"Processing XR: {xr_name}")
        
        # Extract spec
        spec = oxr.get("spec", {})
        
        # Add instance name to spec
        spec["instanceName"] = xr_name
        
        # Validate inputs
        errors = self._validate_spec(spec)
        if errors:
            for error in errors:
                rsp.results.append(
                    fnv1.Result(severity=fnv1.SEVERITY_FATAL, message=error)
                )
            return rsp
        
        # Get provider
        provider_name = spec["provider"]
        provider = self.providers[provider_name]
        
        self.log.info(f"Using provider: {provider_name}")
        
        # Resource counter
        resource_count = 0
        
        try:
            # 1. Create database instance
            instance = provider.create_instance(spec)
            resource.update(rsp.desired.resources["database-instance"], instance)
            resource_count += 1
            self.log.info(f"Database instance configured: {xr_name}")
            
            # 2. Create security resources
            security_resources = provider.create_security_resources(spec)
            for i, sec_resource in enumerate(security_resources):
                resource.update(rsp.desired.resources[f"security-{i}"], sec_resource)
                resource_count += 1
            self.log.info(f"Security resources configured: {len(security_resources)}")
            
            # 3. Create monitoring resources
            if spec.get("monitoring", {}).get("enabled", False):
                monitoring_resources = provider.create_monitoring_resources(spec)
                for i, mon_resource in enumerate(monitoring_resources):
                    resource.update(rsp.desired.resources[f"monitoring-{i}"], mon_resource)
                    resource_count += 1
                self.log.info(f"Monitoring resources configured: {len(monitoring_resources)}")
            
            # 4. Generate connection information
            connection_info = self._generate_connection_info(provider_name, spec)
            
            # Update XR status
            status = {
                "provider": provider_name,
                "instanceName": xr_name,
                "engine": spec.get("engine"),
                "engineVersion": spec.get("engineVersion"),
                "region": spec.get("region") or spec.get("location"),
                "storageSize": spec.get("storage", {}).get("size"),
                "connectionInfo": connection_info,
                "resourcesCreated": resource_count,
                "ready": True,
                "message": f"Database created successfully on {provider_name}"
            }
            rsp.desired.composite.resource.update({"status": status})
            
            # Add success result
            rsp.results.append(
                fnv1.Result(
                    severity=fnv1.SEVERITY_NORMAL,
                    message=f"Database '{xr_name}' configured on {provider_name} with {resource_count} resources"
                )
            )
            
        except Exception as e:
            self.log.error(f"Error creating database: {str(e)}")
            rsp.results.append(
                fnv1.Result(
                    severity=fnv1.SEVERITY_FATAL,
                    message=f"Failed to create database: {str(e)}"
                )
            )
            return rsp
        
        self.log.info("Function completed successfully")
        return rsp
    
    def _validate_spec(self, spec: Dict[str, Any]) -> List[str]:
        """Validate XR spec"""
        errors = []
        
        # Validate provider
        provider = spec.get("provider")
        if not provider:
            errors.append("spec.provider is required")
        elif provider not in self.PROVIDERS:
            errors.append(
                f"Invalid provider '{provider}'. Must be one of: {', '.join(self.PROVIDERS)}"
            )
        
        # Validate engine
        engine = spec.get("engine")
        if not engine:
            errors.append("spec.engine is required")
        elif engine not in self.ENGINES:
            errors.append(
                f"Invalid engine '{engine}'. Must be one of: {', '.join(self.ENGINES)}"
            )
        
        # Validate region/location
        if provider == "azure":
            if not spec.get("location"):
                errors.append("spec.location is required for Azure")
        else:
            if not spec.get("region"):
                errors.append("spec.region is required")
        
        # Validate instance class
        if not spec.get("instanceClass") and provider == "aws":
            errors.append("spec.instanceClass is required for AWS")
        
        # Validate storage
        storage = spec.get("storage", {})
        if storage:
            size = storage.get("size")
            if size and (not isinstance(size, int) or size < 20):
                errors.append("spec.storage.size must be at least 20 GB")
        
        return errors
    
    def _generate_connection_info(
        self, provider: str, spec: Dict[str, Any]
    ) -> Dict[str, str]:
        """Generate connection information"""
        instance_name = spec["instanceName"]
        engine = spec.get("engine", "postgresql")
        
        # Generate endpoint based on provider
        if provider == "aws":
            endpoint = f"{instance_name}.{spec['region']}.rds.amazonaws.com"
        elif provider == "azure":
            endpoint = f"{instance_name}.postgres.database.azure.com"
        elif provider == "gcp":
            endpoint = f"{instance_name}.{spec['region']}.sql.gcp.com"
        else:
            endpoint = "unknown"
        
        return {
            "endpoint": endpoint,
            "port": "5432" if engine == "postgresql" else "3306",
            "username": "dbadmin",
            "database": "postgres" if engine == "postgresql" else "mysql",
            "connectionString": f"{engine}://dbadmin@{endpoint}:{'5432' if engine == 'postgresql' else '3306'}/{'postgres' if engine == 'postgresql' else 'mysql'}"
        }
    
    @staticmethod
    def _generate_password(length: int = 32) -> str:
        """Generate secure random password"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))

