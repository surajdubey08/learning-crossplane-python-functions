"""
AWS Resource Factory Module

Factory methods for creating AWS networking resources.
"""

from typing import Dict, Any, List, Optional


class AWSResourceFactory:
    """
    Factory for creating AWS resource definitions
    
    All methods return dictionaries that represent Crossplane managed resources
    using the Upbound AWS provider.
    """

    @staticmethod
    def create_vpc(
        name: str,
        cidr: str,
        enable_dns_support: bool = True,
        enable_dns_hostnames: bool = True,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create VPC resource"""
        vpc = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "VPC",
            "metadata": {
                "name": name,
                "annotations": {
                    "crossplane.io/external-name": name
                }
            },
            "spec": {
                "forProvider": {
                    "cidrBlock": cidr,
                    "enableDnsSupport": enable_dns_support,
                    "enableDnsHostnames": enable_dns_hostnames
                }
            }
        }

        if tags:
            vpc["spec"]["forProvider"]["tags"] = tags

        return vpc

    @staticmethod
    def create_subnet(
        name: str,
        vpc_name: str,
        cidr: str,
        availability_zone: str,
        is_public: bool = False,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Subnet resource"""
        subnet = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "Subnet",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "vpcIdRef": {"name": vpc_name},
                    "cidrBlock": cidr,
                    "availabilityZone": availability_zone,
                    "mapPublicIpOnLaunch": is_public
                }
            }
        }

        if tags:
            subnet["spec"]["forProvider"]["tags"] = tags

        return subnet

    @staticmethod
    def create_internet_gateway(
        name: str,
        vpc_name: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Internet Gateway resource"""
        igw = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "InternetGateway",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "vpcIdRef": {"name": vpc_name}
                }
            }
        }

        if tags:
            igw["spec"]["forProvider"]["tags"] = tags

        return igw

    @staticmethod
    def create_eip(
        name: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Elastic IP resource"""
        eip = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "EIP",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "vpc": True
                }
            }
        }

        if tags:
            eip["spec"]["forProvider"]["tags"] = tags

        return eip

    @staticmethod
    def create_nat_gateway(
        name: str,
        subnet_name: str,
        eip_name: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create NAT Gateway resource"""
        nat = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "NATGateway",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "subnetIdRef": {"name": subnet_name},
                    "allocationIdRef": {"name": eip_name}
                }
            }
        }

        if tags:
            nat["spec"]["forProvider"]["tags"] = tags

        return nat

    @staticmethod
    def create_route_table(
        name: str,
        vpc_name: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Route Table resource"""
        rt = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "RouteTable",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "vpcIdRef": {"name": vpc_name}
                }
            }
        }

        if tags:
            rt["spec"]["forProvider"]["tags"] = tags

        return rt

    @staticmethod
    def create_route(
        name: str,
        route_table_name: str,
        destination_cidr: str,
        gateway_name: Optional[str] = None,
        nat_gateway_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create Route resource"""
        route = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "Route",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "routeTableIdRef": {"name": route_table_name},
                    "destinationCidrBlock": destination_cidr
                }
            }
        }

        if gateway_name:
            route["spec"]["forProvider"]["gatewayIdRef"] = {"name": gateway_name}
        elif nat_gateway_name:
            route["spec"]["forProvider"]["natGatewayIdRef"] = {"name": nat_gateway_name}

        return route

    @staticmethod
    def create_route_table_association(
        name: str,
        subnet_name: str,
        route_table_name: str
    ) -> Dict[str, Any]:
        """Create Route Table Association resource"""
        return {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "RouteTableAssociation",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "subnetIdRef": {"name": subnet_name},
                    "routeTableIdRef": {"name": route_table_name}
                }
            }
        }

    @staticmethod
    def create_security_group(
        name: str,
        vpc_name: str,
        description: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Security Group resource"""
        sg = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "SecurityGroup",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "vpcIdRef": {"name": vpc_name},
                    "description": description
                }
            }
        }

        if tags:
            sg["spec"]["forProvider"]["tags"] = tags

        return sg

    @staticmethod
    def create_security_group_rule(
        name: str,
        security_group_name: str,
        rule_type: str,  # "ingress" or "egress"
        protocol: str,
        from_port: int,
        to_port: int,
        cidr_blocks: Optional[List[str]] = None,
        source_security_group_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create Security Group Rule resource"""
        rule = {
            "apiVersion": "ec2.aws.upbound.io/v1beta1",
            "kind": "SecurityGroupRule",
            "metadata": {"name": name},
            "spec": {
                "forProvider": {
                    "securityGroupIdRef": {"name": security_group_name},
                    "type": rule_type,
                    "protocol": protocol,
                    "fromPort": from_port,
                    "toPort": to_port
                }
            }
        }

        if cidr_blocks:
            rule["spec"]["forProvider"]["cidrBlocks"] = cidr_blocks
        elif source_security_group_name:
            rule["spec"]["forProvider"]["sourceSecurityGroupIdRef"] = {
                "name": source_security_group_name
            }

        return rule

