"""
Ipsec Udp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: ipsecUdp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_ipsec_udp_local_and: Get the IPSEC UDP local and peer ports 
    - configure_ipsec_udp_ports: Configure IPSEC UDP Ports 
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_ipsec_udp_local_and(
    appliance: dict,
) -> dict:
    """
    Get the IPSEC UDP local and peer ports 
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_ipsec_udp_local_and(appliance)
    """
    logger.debug(f"get_ipsec_udp_local_and(appliance={appliance})")
    
    url = RestURL.SYSTEM_IPSEC_UDP_PORTS
    
    return applianceGetBySp(url, appliance)


def configure_ipsec_udp_ports(
    appliance: dict,
    ipsec_udp_local_ports: Optional[List[str]] = None,
    ipsec_udp_peer_ports: Optional[List[str]] = None,
) -> dict:
    """
    Configure IPSEC UDP Ports 
    
    Args:
        appliance: Appliance dict object with session
        ipsec_udp_local_ports: The appliance's ipsec udp port(s)
        ipsec_udp_peer_ports: The ports of the appliance's HA peers
    
    Returns:
        dict: API response
    
    Example:
        >>> configure_ipsec_udp_ports(appliance)
    """
    logger.debug(f"configure_ipsec_udp_ports(appliance={appliance})")
    
    url = RestURL.SYSTEM_IPSEC_UDP_PORTS
    
    payload = {
        "ipsecUdpLocalPorts": ipsec_udp_local_ports,
        "ipsecUdpPeerPorts": ipsec_udp_peer_ports,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_ipsecUdp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure ipsecUdp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_ipsecUdp("<redacted-ip>", config)
    """
    logger.info(f"Configuring ipsecUdp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_ipsecUdp is a template - customize for your use case")
    return {}

