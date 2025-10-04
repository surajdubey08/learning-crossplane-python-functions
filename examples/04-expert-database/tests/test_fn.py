"""
Unit tests for Multi-Cloud Database Function

Tests demonstrate:
- Provider selection and configuration
- Input validation
- Resource creation for each provider
- Error handling
- Mocking for external dependencies
"""

import pytest
from unittest.mock import Mock, patch
from function.fn import (
    FunctionRunner, 
    AWSProvider, 
    AzureProvider, 
    GCPProvider
)
from crossplane.function.proto.v1 import run_function_pb2 as fnv1


class TestProviders:
    """Test individual provider implementations"""
    
    def test_aws_provider_creates_instance(self):
        """Test AWS RDS instance creation"""
        provider = AWSProvider()
        spec = {
            "instanceName": "test-db",
            "region": "us-east-1",
            "engine": "postgresql",
            "engineVersion": "15.3",
            "instanceClass": "db.t3.medium",
            "storage": {
                "size": 100,
                "type": "gp3",
                "encrypted": True
            },
            "backup": {
                "retentionDays": 7
            },
            "tags": {
                "Environment": "test"
            }
        }
        
        instance = provider.create_instance(spec)
        
        assert instance["apiVersion"] == "rds.aws.upbound.io/v1beta1"
        assert instance["kind"] == "Instance"
        assert instance["metadata"]["name"] == "test-db"
        assert instance["spec"]["forProvider"]["engine"] == "postgresql"
        assert instance["spec"]["forProvider"]["engineVersion"] == "15.3"
        assert instance["spec"]["forProvider"]["region"] == "us-east-1"
        assert instance["spec"]["forProvider"]["storageEncrypted"] is True
    
    def test_aws_provider_creates_security_resources(self):
        """Test AWS security group creation"""
        provider = AWSProvider()
        spec = {
            "instanceName": "test-db",
            "region": "us-east-1",
            "tags": {}
        }
        
        resources = provider.create_security_resources(spec)
        
        assert len(resources) == 1
        assert resources[0]["kind"] == "SecurityGroup"
    
    def test_aws_provider_creates_monitoring(self):
        """Test AWS CloudWatch alarm creation"""
        provider = AWSProvider()
        spec = {
            "instanceName": "test-db",
            "region": "us-east-1",
            "monitoring": {
                "enabled": True
            }
        }
        
        resources = provider.create_monitoring_resources(spec)
        
        assert len(resources) >= 1
        assert resources[0]["kind"] == "MetricAlarm"
    
    def test_azure_provider_creates_instance(self):
        """Test Azure PostgreSQL instance creation"""
        provider = AzureProvider()
        spec = {
            "instanceName": "test-db",
            "location": "eastus",
            "engine": "postgresql",
            "engineVersion": "11",
            "sku": {
                "name": "B_Gen5_1"
            },
            "storage": {
                "size": 100
            }
        }
        
        instance = provider.create_instance(spec)
        
        assert instance["apiVersion"] == "dbforpostgresql.azure.upbound.io/v1beta1"
        assert instance["kind"] == "Server"
        assert instance["spec"]["forProvider"]["location"] == "eastus"
    
    def test_gcp_provider_creates_instance(self):
        """Test GCP Cloud SQL instance creation"""
        provider = GCPProvider()
        spec = {
            "instanceName": "test-db",
            "region": "us-central1",
            "engine": "postgresql",
            "engineVersion": "15",
            "instanceClass": "db-f1-micro",
            "storage": {
                "size": 100
            },
            "backup": {
                "enabled": True
            }
        }
        
        instance = provider.create_instance(spec)
        
        assert instance["apiVersion"] == "sql.gcp.upbound.io/v1beta1"
        assert instance["kind"] == "DatabaseInstance"
        assert instance["spec"]["forProvider"]["region"] == "us-central1"


class TestFunctionRunner:
    """Test main function orchestration"""
    
    def test_validates_required_provider(self):
        """Test that provider is required"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "engine": "postgresql"
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        assert len(rsp.results) > 0
        assert rsp.results[0].severity == fnv1.SEVERITY_FATAL
        assert "provider" in rsp.results[0].message
    
    def test_validates_provider_value(self):
        """Test that provider must be valid"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "invalid-provider",
                "engine": "postgresql"
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        assert len(rsp.results) > 0
        assert rsp.results[0].severity == fnv1.SEVERITY_FATAL
        assert "Invalid provider" in rsp.results[0].message
    
    def test_validates_required_engine(self):
        """Test that engine is required"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1"
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        assert len(rsp.results) > 0
        assert any("engine" in r.message for r in rsp.results)
    
    def test_validates_storage_size(self):
        """Test storage size validation"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1",
                "engine": "postgresql",
                "instanceClass": "db.t3.medium",
                "storage": {
                    "size": 10  # Too small
                }
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        assert len(rsp.results) > 0
        assert any("storage.size" in r.message for r in rsp.results)
    
    def test_creates_aws_database_successfully(self):
        """Test successful AWS database creation"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1",
                "engine": "postgresql",
                "engineVersion": "15.3",
                "instanceClass": "db.t3.medium",
                "storage": {
                    "size": 100,
                    "type": "gp3",
                    "encrypted": True
                },
                "backup": {
                    "enabled": True,
                    "retentionDays": 7
                },
                "monitoring": {
                    "enabled": True
                }
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        # Should have success result
        assert len(rsp.results) > 0
        assert rsp.results[0].severity == fnv1.SEVERITY_NORMAL
        
        # Should create database instance
        assert "database-instance" in rsp.desired.resources
        
        # Should create security resources
        assert "security-0" in rsp.desired.resources
        
        # Should create monitoring resources
        assert "monitoring-0" in rsp.desired.resources
        
        # Should update status
        status = rsp.desired.composite.resource["status"]
        assert status["provider"] == "aws"
        assert status["ready"] is True
        assert "connectionInfo" in status
    
    def test_creates_azure_database_successfully(self):
        """Test successful Azure database creation"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "azure",
                "location": "eastus",
                "engine": "postgresql",
                "engineVersion": "11",
                "storage": {
                    "size": 100
                }
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        assert len(rsp.results) > 0
        assert rsp.results[0].severity == fnv1.SEVERITY_NORMAL
        assert "database-instance" in rsp.desired.resources
        
        # Check Azure-specific fields
        instance = rsp.desired.resources["database-instance"].resource
        assert instance["kind"] == "Server"
        assert "dbforpostgresql.azure" in instance["apiVersion"]
    
    def test_connection_info_generation(self):
        """Test connection information generation"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "prod-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1",
                "engine": "postgresql",
                "instanceClass": "db.t3.medium",
                "storage": {"size": 100}
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        status = rsp.desired.composite.resource["status"]
        conn_info = status["connectionInfo"]
        
        assert "endpoint" in conn_info
        assert "port" in conn_info
        assert "username" in conn_info
        assert "database" in conn_info
        assert "connectionString" in conn_info
        assert "postgresql://" in conn_info["connectionString"]
    
    def test_handles_missing_monitoring_config(self):
        """Test that monitoring is optional"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1",
                "engine": "postgresql",
                "instanceClass": "db.t3.medium",
                "storage": {"size": 100}
                # No monitoring config
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        # Should succeed
        assert rsp.results[0].severity == fnv1.SEVERITY_NORMAL
        
        # Should not create monitoring resources
        assert "monitoring-0" not in rsp.desired.resources
    
    def test_password_generation(self):
        """Test password generation"""
        password = FunctionRunner._generate_password(32)
        
        assert len(password) == 32
        assert any(c.isalpha() for c in password)
        assert any(c.isdigit() for c in password)
    
    def test_resource_count_in_status(self):
        """Test that resource count is tracked in status"""
        runner = FunctionRunner()
        req = fnv1.RunFunctionRequest()
        
        req.observed.composite.resource.update({
            "metadata": {"name": "test-db"},
            "spec": {
                "provider": "aws",
                "region": "us-east-1",
                "engine": "postgresql",
                "instanceClass": "db.t3.medium",
                "storage": {"size": 100},
                "monitoring": {"enabled": True}
            }
        })
        
        rsp = runner.RunFunction(req, None)
        
        status = rsp.desired.composite.resource["status"]
        assert "resourcesCreated" in status
        assert status["resourcesCreated"] >= 3  # instance + security + monitoring


class TestValidation:
    """Test validation logic"""
    
    def test_validate_spec_returns_errors_for_invalid_input(self):
        """Test validation returns all errors"""
        runner = FunctionRunner()
        
        spec = {
            "provider": "invalid",
            "engine": "invalid",
            "storage": {
                "size": 5  # Too small
            }
        }
        
        errors = runner._validate_spec(spec)
        
        assert len(errors) > 0
        assert any("provider" in e for e in errors)
        assert any("engine" in e for e in errors)
        assert any("storage" in e for e in errors)
    
    def test_validate_spec_accepts_valid_input(self):
        """Test validation passes for valid input"""
        runner = FunctionRunner()
        
        spec = {
            "instanceName": "test-db",
            "provider": "aws",
            "region": "us-east-1",
            "engine": "postgresql",
            "instanceClass": "db.t3.medium",
            "storage": {
                "size": 100
            }
        }
        
        errors = runner._validate_spec(spec)
        
        assert len(errors) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

