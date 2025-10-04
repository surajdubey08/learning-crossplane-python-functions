"""
CIDR Calculator Module

Handles IP address calculations and CIDR block splitting for VPC and subnets.
"""

import ipaddress
from typing import List, Optional


class CIDRCalculator:
    """
    Utility class for CIDR calculations
    
    Provides methods to:
    - Validate CIDR notation
    - Split CIDR blocks into subnets
    - Check if CIDRs overlap
    """

    @staticmethod
    def validate_cidr(cidr: str) -> bool:
        """
        Validate CIDR notation
        
        Args:
            cidr: CIDR string (e.g., "10.0.0.0/16")
            
        Returns:
            True if valid, False otherwise
        """
        try:
            ipaddress.ip_network(cidr, strict=True)
            return True
        except (ValueError, ipaddress.AddressValueError):
            return False

    @staticmethod
    def split_cidr(vpc_cidr: str, subnet_count: int, subnet_prefix: int = 24) -> List[str]:
        """
        Split a VPC CIDR into smaller subnet CIDRs
        
        Args:
            vpc_cidr: The VPC CIDR block (e.g., "10.0.0.0/16")
            subnet_count: Number of subnets to create
            subnet_prefix: Prefix length for subnets (default: 24 for /24 subnets)
            
        Returns:
            List of subnet CIDR strings
            
        Raises:
            ValueError: If subnet count exceeds available space
        """
        network = ipaddress.ip_network(vpc_cidr)
        
        # Calculate maximum possible subnets
        max_subnets = 2 ** (subnet_prefix - network.prefixlen)
        
        if subnet_count > max_subnets:
            raise ValueError(
                f"Cannot create {subnet_count} subnets with /{subnet_prefix} "
                f"from {vpc_cidr}. Maximum is {max_subnets}"
            )
        
        # Generate subnets
        subnets = list(network.subnets(new_prefix=subnet_prefix))
        return [str(subnet) for subnet in subnets[:subnet_count]]

    @staticmethod
    def cidrs_overlap(cidr1: str, cidr2: str) -> bool:
        """
        Check if two CIDR blocks overlap
        
        Args:
            cidr1: First CIDR block
            cidr2: Second CIDR block
            
        Returns:
            True if they overlap, False otherwise
        """
        network1 = ipaddress.ip_network(cidr1)
        network2 = ipaddress.ip_network(cidr2)
        
        return network1.overlaps(network2)

    @staticmethod
    def calculate_available_ips(cidr: str) -> int:
        """
        Calculate number of available IP addresses in a CIDR block
        
        AWS reserves 5 IPs per subnet (first 4 and last 1)
        
        Args:
            cidr: CIDR block
            
        Returns:
            Number of usable IP addresses
        """
        network = ipaddress.ip_network(cidr)
        total_ips = network.num_addresses
        
        # AWS reserves 5 IPs per subnet
        return max(0, total_ips - 5)

    @staticmethod
    def get_subnet_info(cidr: str) -> dict:
        """
        Get detailed information about a subnet CIDR
        
        Args:
            cidr: Subnet CIDR
            
        Returns:
            Dictionary with subnet details
        """
        network = ipaddress.ip_network(cidr)
        
        return {
            "cidr": str(network),
            "networkAddress": str(network.network_address),
            "broadcastAddress": str(network.broadcast_address),
            "prefixLength": network.prefixlen,
            "totalIps": network.num_addresses,
            "usableIps": CIDRCalculator.calculate_available_ips(cidr),
            "firstUsableIp": str(network.network_address + 4),  # AWS reserves first 4
            "lastUsableIp": str(network.broadcast_address - 1)  # AWS reserves last 1
        }

