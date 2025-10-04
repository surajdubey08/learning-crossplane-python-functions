"""
Advanced VPC Function

This advanced example demonstrates:
- Dynamic resource generation based on user input
- CIDR calculation and subnet splitting
- Complex resource dependencies
- Modular code organization with helper classes
- Comprehensive validation and error handling

Expected XR Schema:
---
spec:
  vpcName: string                    # VPC name (required)
  vpcCidr: string                    # VPC CIDR block (required)
  region: string                     # AWS region (required)
  availabilityZones: array[string]   # AZs to use (required)
  publicSubnetCount: int             # Number of public subnets
  privateSubnetCount: int            # Number of private subnets
  enableNatGateway: bool             # Enable NAT Gateway
  singleNatGateway: bool             # Use single NAT vs one per AZ
  enableDnsSupport: bool             # Enable DNS support
  enableDnsHostnames: bool           # Enable DNS hostnames
  tags: map<string,string>           # Resource tags
"""

import grpc
from typing import Dict, List, Any, Tuple

from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1

from function.cidr_calculator import CIDRCalculator
from function.resource_factory import AWSResourceFactory


class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """
    Creates a complete VPC with dynamic subnet configuration
    """

    def __init__(self):
        self.log = logging.get_logger()
        self.calculator = CIDRCalculator()
        self.factory = AWSResourceFactory()

    def RunFunction(
        self, req: fnv1.RunFunctionRequest, _: grpc.ServicerContext
    ) -> fnv1.RunFunctionResponse:
        """
        Create VPC with dynamic networking resources
        """
        self.log.info("Starting advanced VPC function")

        rsp = fnv1.RunFunctionResponse()

        # Get observed XR
        oxr = req.observed.composite.resource
        xr_name = oxr.get("metadata", {}).get("name", "unknown")
        self.log.info(f"Processing XR: {xr_name}")

        # Extract spec
        spec = oxr.get("spec", {})

        # Validate inputs
        errors = self._validate_spec(spec)
        if errors:
            for error in errors:
                rsp.results.append(
                    fnv1.Result(severity=fnv1.SEVERITY_FATAL, message=error)
                )
            return rsp

        # Extract validated fields
        vpc_name = spec["vpcName"]
        vpc_cidr = spec["vpcCidr"]
        region = spec["region"]
        availability_zones = spec["availabilityZones"]
        public_count = spec.get("publicSubnetCount", len(availability_zones))
        private_count = spec.get("privateSubnetCount", len(availability_zones))
        enable_nat = spec.get("enableNatGateway", True)
        single_nat = spec.get("singleNatGateway", False)
        enable_dns_support = spec.get("enableDnsSupport", True)
        enable_dns_hostnames = spec.get("enableDnsHostnames", True)
        tags = spec.get("tags", {})

        self.log.info(
            f"Creating VPC: {vpc_name} ({vpc_cidr}) with "
            f"{public_count} public + {private_count} private subnets"
        )

        # Calculate subnet CIDRs
        total_subnets = public_count + private_count
        try:
            subnet_cidrs = self.calculator.split_cidr(vpc_cidr, total_subnets)
        except ValueError as e:
            rsp.results.append(
                fnv1.Result(severity=fnv1.SEVERITY_FATAL, message=str(e))
            )
            return rsp

        public_cidrs = subnet_cidrs[:public_count]
        private_cidrs = subnet_cidrs[public_count:total_subnets]

        self.log.info(f"Calculated {len(subnet_cidrs)} subnet CIDRs")

        # Resource counter
        resource_count = 0

        # 1. Create VPC
        vpc = self.factory.create_vpc(
            vpc_name, vpc_cidr,
            enable_dns_support, enable_dns_hostnames,
            self._add_name_tag(tags, vpc_name)
        )
        resource.update(rsp.desired.resources[vpc_name], vpc)
        resource_count += 1
        self.log.info(f"VPC configured: {vpc_name}")

        # 2. Create Internet Gateway
        igw_name = f"{vpc_name}-igw"
        igw = self.factory.create_internet_gateway(
            igw_name, vpc_name,
            self._add_name_tag(tags, igw_name)
        )
        resource.update(rsp.desired.resources[igw_name], igw)
        resource_count += 1
        self.log.info("Internet Gateway configured")

        # 3. Create Public Subnets
        public_subnet_names = []
        for i, (az, cidr) in enumerate(zip(availability_zones, public_cidrs)):
            subnet_name = f"{vpc_name}-public-{i}"
            subnet = self.factory.create_subnet(
                subnet_name, vpc_name, cidr, az,
                is_public=True,
                tags=self._add_name_tag(tags, subnet_name)
            )
            resource.update(rsp.desired.resources[subnet_name], subnet)
            public_subnet_names.append(subnet_name)
            resource_count += 1
            self.log.info(f"Public subnet configured: {subnet_name} ({cidr}) in {az}")

        # 4. Create Private Subnets
        private_subnet_names = []
        for i, (az, cidr) in enumerate(zip(availability_zones, private_cidrs)):
            subnet_name = f"{vpc_name}-private-{i}"
            subnet = self.factory.create_subnet(
                subnet_name, vpc_name, cidr, az,
                is_public=False,
                tags=self._add_name_tag(tags, subnet_name)
            )
            resource.update(rsp.desired.resources[subnet_name], subnet)
            private_subnet_names.append(subnet_name)
            resource_count += 1
            self.log.info(f"Private subnet configured: {subnet_name} ({cidr}) in {az}")

        # 5. Create NAT Gateways (if enabled)
        nat_gateway_names = []
        if enable_nat:
            nat_count = 1 if single_nat else len(public_subnet_names)
            for i in range(nat_count):
                eip_name = f"{vpc_name}-nat-eip-{i}"
                nat_name = f"{vpc_name}-nat-{i}"
                subnet_for_nat = public_subnet_names[i]

                # Create EIP
                eip = self.factory.create_eip(
                    eip_name,
                    self._add_name_tag(tags, eip_name)
                )
                resource.update(rsp.desired.resources[eip_name], eip)
                resource_count += 1

                # Create NAT Gateway
                nat = self.factory.create_nat_gateway(
                    nat_name, subnet_for_nat, eip_name,
                    self._add_name_tag(tags, nat_name)
                )
                resource.update(rsp.desired.resources[nat_name], nat)
                nat_gateway_names.append(nat_name)
                resource_count += 1

            self.log.info(f"NAT Gateways configured: {len(nat_gateway_names)}")

        # 6. Create Route Tables and Routes
        # Public route table (one for all public subnets)
        public_rt_name = f"{vpc_name}-public-rt"
        public_rt = self.factory.create_route_table(
            public_rt_name, vpc_name,
            self._add_name_tag(tags, public_rt_name)
        )
        resource.update(rsp.desired.resources[public_rt_name], public_rt)
        resource_count += 1

        # Public route to Internet Gateway
        public_route_name = f"{public_rt_name}-igw-route"
        public_route = self.factory.create_route(
            public_route_name, public_rt_name, "0.0.0.0/0",
            gateway_name=igw_name
        )
        resource.update(rsp.desired.resources[public_route_name], public_route)
        resource_count += 1

        # Associate public subnets with public route table
        for i, subnet_name in enumerate(public_subnet_names):
            assoc_name = f"{subnet_name}-rt-assoc"
            assoc = self.factory.create_route_table_association(
                assoc_name, subnet_name, public_rt_name
            )
            resource.update(rsp.desired.resources[assoc_name], assoc)
            resource_count += 1

        # Private route tables (one per AZ or one shared)
        for i, subnet_name in enumerate(private_subnet_names):
            private_rt_name = f"{vpc_name}-private-rt-{i}"
            private_rt = self.factory.create_route_table(
                private_rt_name, vpc_name,
                self._add_name_tag(tags, private_rt_name)
            )
            resource.update(rsp.desired.resources[private_rt_name], private_rt)
            resource_count += 1

            # Route to NAT Gateway (if enabled)
            if enable_nat:
                nat_index = 0 if single_nat else i
                nat_name = nat_gateway_names[nat_index]
                private_route_name = f"{private_rt_name}-nat-route"
                private_route = self.factory.create_route(
                    private_route_name, private_rt_name, "0.0.0.0/0",
                    nat_gateway_name=nat_name
                )
                resource.update(rsp.desired.resources[private_route_name], private_route)
                resource_count += 1

            # Associate private subnet with route table
            assoc_name = f"{subnet_name}-rt-assoc"
            assoc = self.factory.create_route_table_association(
                assoc_name, subnet_name, private_rt_name
            )
            resource.update(rsp.desired.resources[assoc_name], assoc)
            resource_count += 1

        self.log.info(f"Route tables and associations configured")

        # 7. Create default security group
        sg_name = f"{vpc_name}-default-sg"
        sg = self.factory.create_security_group(
            sg_name, vpc_name,
            f"Default security group for {vpc_name}",
            self._add_name_tag(tags, sg_name)
        )
        resource.update(rsp.desired.resources[sg_name], sg)
        resource_count += 1

        # Allow all egress traffic
        egress_rule_name = f"{sg_name}-egress-all"
        egress_rule = self.factory.create_security_group_rule(
            egress_rule_name, sg_name, "egress", "-1", 0, 0,
            cidr_blocks=["0.0.0.0/0"]
        )
        resource.update(rsp.desired.resources[egress_rule_name], egress_rule)
        resource_count += 1

        self.log.info("Security group configured")

        # Update XR status
        status = {
            "vpcId": vpc_name,
            "vpcCidr": vpc_cidr,
            "region": region,
            "availabilityZones": availability_zones,
            "subnets": {
                "public": [
                    {"name": name, "cidr": cidr, "az": az}
                    for name, cidr, az in zip(public_subnet_names, public_cidrs, availability_zones)
                ],
                "private": [
                    {"name": name, "cidr": cidr, "az": az}
                    for name, cidr, az in zip(private_subnet_names, private_cidrs, availability_zones)
                ]
            },
            "natGateways": nat_gateway_names,
            "internetGateway": igw_name,
            "resourcesCreated": resource_count,
            "ready": True
        }
        rsp.desired.composite.resource.update({"status": status})

        # Add success result
        rsp.results.append(
            fnv1.Result(
                severity=fnv1.SEVERITY_NORMAL,
                message=f"VPC '{vpc_name}' configured with {resource_count} resources: "
                        f"{len(public_subnet_names)} public subnets, "
                        f"{len(private_subnet_names)} private subnets, "
                        f"{len(nat_gateway_names)} NAT gateways"
            )
        )

        self.log.info(f"Function completed successfully. Created {resource_count} resources")
        return rsp

    def _validate_spec(self, spec: Dict[str, Any]) -> List[str]:
        """Validate XR spec and return list of errors"""
        errors = []

        # Required fields
        if "vpcName" not in spec or not spec["vpcName"]:
            errors.append("spec.vpcName is required")

        if "vpcCidr" not in spec or not spec["vpcCidr"]:
            errors.append("spec.vpcCidr is required")
        elif not self.calculator.validate_cidr(spec["vpcCidr"]):
            errors.append(f"Invalid VPC CIDR: {spec.get('vpcCidr')}")

        if "region" not in spec or not spec["region"]:
            errors.append("spec.region is required")

        if "availabilityZones" not in spec or not spec["availabilityZones"]:
            errors.append("spec.availabilityZones is required")
        elif len(spec["availabilityZones"]) < 1:
            errors.append("At least one availability zone is required")

        return errors

    def _add_name_tag(self, base_tags: Dict[str, str], name: str) -> Dict[str, str]:
        """Add Name tag to base tags"""
        tags = base_tags.copy()
        tags["Name"] = name
        return tags

