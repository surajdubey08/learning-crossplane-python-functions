"""
S3 Bucket with Policies Function

This intermediate example demonstrates:
- Creating multiple related AWS resources
- Resource dependencies and references
- Conditional resource creation
- Input validation
- Complex configurations

Expected XR Schema:
---
spec:
  bucketName: string               # S3 bucket name (required)
  region: string                   # AWS region (required)
  versioning: boolean              # Enable versioning (optional, default: false)
  blockPublicAccess: boolean       # Block public access (optional, default: true)
  lifecycleRules: array            # Lifecycle rules (optional)
    - transitionDays: int          # Days before transition
      storageClass: string         # Target storage class
    - expirationDays: int          # Days before deletion
  policy: string                   # Bucket policy JSON (optional)
  tags: map<string,string>         # Resource tags (optional)
"""

import json
import re
import grpc
from typing import Dict, List, Optional, Any

from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1


class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """Creates S3 bucket with related resources (versioning, lifecycle, policies)"""

    # Valid AWS regions
    VALID_REGIONS = [
        "us-east-1", "us-east-2", "us-west-1", "us-west-2",
        "eu-west-1", "eu-west-2", "eu-west-3", "eu-central-1",
        "ap-south-1", "ap-southeast-1", "ap-southeast-2", "ap-northeast-1",
        "ca-central-1", "sa-east-1"
    ]

    # Valid storage classes for lifecycle transitions
    VALID_STORAGE_CLASSES = [
        "STANDARD_IA", "ONEZONE_IA", "INTELLIGENT_TIERING",
        "GLACIER", "DEEP_ARCHIVE", "GLACIER_IR"
    ]

    def __init__(self):
        self.log = logging.get_logger()

    def RunFunction(
        self, req: fnv1.RunFunctionRequest, _: grpc.ServicerContext
    ) -> fnv1.RunFunctionResponse:
        """
        Create S3 bucket with policies and configurations
        """
        self.log.info("Starting S3 bucket function")

        rsp = fnv1.RunFunctionResponse()

        # Get the observed composite resource
        oxr = req.observed.composite.resource
        xr_name = oxr.get("metadata", {}).get("name", "unknown")
        self.log.info(f"Processing XR: {xr_name}")

        # Extract spec
        spec = oxr.get("spec", {})

        # Validate and extract required fields
        bucket_name = spec.get("bucketName", "")
        region = spec.get("region", "")

        # Validate required fields
        errors = self._validate_inputs(bucket_name, region, spec)
        if errors:
            for error in errors:
                rsp.results.append(
                    fnv1.Result(
                        severity=fnv1.SEVERITY_FATAL,
                        message=error
                    )
                )
            return rsp

        # Extract optional fields
        versioning = spec.get("versioning", False)
        block_public_access = spec.get("blockPublicAccess", True)
        lifecycle_rules = spec.get("lifecycleRules", [])
        policy = spec.get("policy", "")
        tags = spec.get("tags", {})

        self.log.info(f"Creating S3 bucket: {bucket_name} in {region}")

        # Create resources
        resources_created = {}

        # 1. Create S3 Bucket
        bucket = self._create_bucket(bucket_name, region, tags)
        resource.update(rsp.desired.resources["bucket"], bucket)
        resources_created["bucket"] = True
        self.log.info("Bucket configuration added")

        # 2. Create BucketVersioning (conditional)
        if versioning:
            versioning_config = self._create_versioning(bucket_name)
            resource.update(rsp.desired.resources["versioning"], versioning_config)
            resources_created["versioning"] = True
            self.log.info("Versioning configuration added")

        # 3. Create BucketPublicAccessBlock
        if block_public_access:
            public_access_block = self._create_public_access_block(bucket_name)
            resource.update(rsp.desired.resources["public-access-block"], public_access_block)
            resources_created["publicAccessBlock"] = True
            self.log.info("Public access block added")

        # 4. Create BucketLifecycleConfiguration (conditional)
        if lifecycle_rules:
            lifecycle_config = self._create_lifecycle(bucket_name, lifecycle_rules)
            resource.update(rsp.desired.resources["lifecycle"], lifecycle_config)
            resources_created["lifecycle"] = True
            self.log.info(f"Lifecycle configuration added with {len(lifecycle_rules)} rules")

        # 5. Create BucketPolicy (conditional)
        if policy:
            bucket_policy = self._create_policy(bucket_name, policy)
            resource.update(rsp.desired.resources["policy"], bucket_policy)
            resources_created["policy"] = True
            self.log.info("Bucket policy added")

        # Update XR status
        status = {
            "bucketName": bucket_name,
            "bucketArn": f"arn:aws:s3:::{bucket_name}",
            "region": region,
            "versioningEnabled": versioning,
            "publicAccessBlocked": block_public_access,
            "resourcesCreated": resources_created,
            "endpoint": f"https://{bucket_name}.s3.{region}.amazonaws.com",
            "ready": True
        }
        rsp.desired.composite.resource.update({"status": status})

        # Add success result
        resource_count = len(resources_created)
        rsp.results.append(
            fnv1.Result(
                severity=fnv1.SEVERITY_NORMAL,
                message=f"S3 bucket '{bucket_name}' configured with {resource_count} resources"
            )
        )

        self.log.info("Function completed successfully")
        return rsp

    def _validate_inputs(
        self, bucket_name: str, region: str, spec: Dict[str, Any]
    ) -> List[str]:
        """
        Validate all inputs and return list of errors
        """
        errors = []

        # Validate bucket name
        if not bucket_name:
            errors.append("spec.bucketName is required")
        elif not self._is_valid_bucket_name(bucket_name):
            errors.append(
                f"Invalid bucket name '{bucket_name}'. "
                "Must be 3-63 characters, lowercase letters, numbers, hyphens only"
            )

        # Validate region
        if not region:
            errors.append("spec.region is required")
        elif region not in self.VALID_REGIONS:
            errors.append(
                f"Invalid region '{region}'. "
                f"Must be one of: {', '.join(self.VALID_REGIONS)}"
            )

        # Validate lifecycle rules
        lifecycle_rules = spec.get("lifecycleRules", [])
        for i, rule in enumerate(lifecycle_rules):
            rule_errors = self._validate_lifecycle_rule(rule, i)
            errors.extend(rule_errors)

        # Validate policy JSON
        policy = spec.get("policy", "")
        if policy:
            try:
                json.loads(policy)
            except json.JSONDecodeError as e:
                errors.append(f"Invalid policy JSON: {str(e)}")

        return errors

    def _is_valid_bucket_name(self, name: str) -> bool:
        """
        Validate S3 bucket naming rules
        """
        if len(name) < 3 or len(name) > 63:
            return False

        # Must match bucket name pattern
        pattern = r'^[a-z0-9][a-z0-9-]*[a-z0-9]$'
        if not re.match(pattern, name):
            return False

        # No consecutive hyphens
        if '--' in name:
            return False

        # No IP address format
        if re.match(r'^\d+\.\d+\.\d+\.\d+$', name):
            return False

        return True

    def _validate_lifecycle_rule(self, rule: Dict[str, Any], index: int) -> List[str]:
        """
        Validate a single lifecycle rule
        """
        errors = []

        transition_days = rule.get("transitionDays")
        expiration_days = rule.get("expirationDays")
        storage_class = rule.get("storageClass")

        if transition_days is not None:
            if not isinstance(transition_days, int) or transition_days < 0:
                errors.append(
                    f"lifecycleRules[{index}].transitionDays must be a positive integer"
                )

            if storage_class not in self.VALID_STORAGE_CLASSES:
                errors.append(
                    f"lifecycleRules[{index}].storageClass must be one of: "
                    f"{', '.join(self.VALID_STORAGE_CLASSES)}"
                )

        if expiration_days is not None:
            if not isinstance(expiration_days, int) or expiration_days < 1:
                errors.append(
                    f"lifecycleRules[{index}].expirationDays must be a positive integer"
                )

            if transition_days and expiration_days <= transition_days:
                errors.append(
                    f"lifecycleRules[{index}].expirationDays must be greater than transitionDays"
                )

        return errors

    def _create_bucket(
        self, name: str, region: str, tags: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Create S3 Bucket resource
        """
        bucket = {
            "apiVersion": "s3.aws.upbound.io/v1beta1",
            "kind": "Bucket",
            "metadata": {
                "name": name,
                "annotations": {
                    "crossplane.io/external-name": name
                }
            },
            "spec": {
                "forProvider": {
                    "region": region
                }
            }
        }

        # Add tags if provided
        if tags:
            bucket["spec"]["forProvider"]["tags"] = tags

        return bucket

    def _create_versioning(self, bucket_name: str) -> Dict[str, Any]:
        """
        Create BucketVersioning resource
        """
        return {
            "apiVersion": "s3.aws.upbound.io/v1beta1",
            "kind": "BucketVersioningV2",
            "metadata": {
                "name": f"{bucket_name}-versioning"
            },
            "spec": {
                "forProvider": {
                    "bucketRef": {
                        "name": bucket_name
                    },
                    "versioningConfiguration": [{
                        "status": "Enabled"
                    }]
                }
            }
        }

    def _create_public_access_block(self, bucket_name: str) -> Dict[str, Any]:
        """
        Create BucketPublicAccessBlock resource
        """
        return {
            "apiVersion": "s3.aws.upbound.io/v1beta1",
            "kind": "BucketPublicAccessBlock",
            "metadata": {
                "name": f"{bucket_name}-public-access-block"
            },
            "spec": {
                "forProvider": {
                    "bucketRef": {
                        "name": bucket_name
                    },
                    "blockPublicAcls": True,
                    "blockPublicPolicy": True,
                    "ignorePublicAcls": True,
                    "restrictPublicBuckets": True
                }
            }
        }

    def _create_lifecycle(
        self, bucket_name: str, rules: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create BucketLifecycleConfiguration resource
        """
        lifecycle_rules = []

        for i, rule in enumerate(rules):
            rule_name = rule.get("name", f"rule-{i}")
            lifecycle_rule = {
                "id": rule_name,
                "status": "Enabled"
            }

            # Add transition if specified
            if "transitionDays" in rule and "storageClass" in rule:
                lifecycle_rule["transition"] = [{
                    "days": rule["transitionDays"],
                    "storageClass": rule["storageClass"]
                }]

            # Add expiration if specified
            if "expirationDays" in rule:
                lifecycle_rule["expiration"] = [{
                    "days": rule["expirationDays"]
                }]

            lifecycle_rules.append(lifecycle_rule)

        return {
            "apiVersion": "s3.aws.upbound.io/v1beta1",
            "kind": "BucketLifecycleConfiguration",
            "metadata": {
                "name": f"{bucket_name}-lifecycle"
            },
            "spec": {
                "forProvider": {
                    "bucketRef": {
                        "name": bucket_name
                    },
                    "rule": lifecycle_rules
                }
            }
        }

    def _create_policy(self, bucket_name: str, policy: str) -> Dict[str, Any]:
        """
        Create BucketPolicy resource
        """
        return {
            "apiVersion": "s3.aws.upbound.io/v1beta1",
            "kind": "BucketPolicy",
            "metadata": {
                "name": f"{bucket_name}-policy"
            },
            "spec": {
                "forProvider": {
                    "bucketRef": {
                        "name": bucket_name
                    },
                    "policy": policy
                }
            }
        }

