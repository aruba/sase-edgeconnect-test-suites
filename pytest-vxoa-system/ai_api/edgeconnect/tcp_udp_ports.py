"""
Tcp Udp Ports REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: tcpUdpPorts

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_tcp_udp_ports: Get TCP/UDP ports data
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


def get_tcp_udp_ports(
    appliance: dict,
) -> dict:
    """
    Get TCP/UDP ports data
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_tcp_udp_ports(appliance)
    """
    logger.debug(f"get_tcp_udp_ports(appliance={appliance})")
    
    url = RestURL.TCP_UDP_PORTS
    
    return applianceGetBySp(url, appliance)