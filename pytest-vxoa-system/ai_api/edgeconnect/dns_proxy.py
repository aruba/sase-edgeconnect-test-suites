"""
Dns Proxy REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: dnsProxy

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_dns_proxy_config: Get the DNS proxy config
    - modify_dns_proxy_config: Modify the DNS proxy config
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


def get_dns_proxy_config(
    appliance: dict,
) -> dict:
    """
    Get the DNS proxy config
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dns_proxy_config(appliance)
    """
    logger.debug(f"get_dns_proxy_config(appliance={appliance})")
    
    url = RestURL.DNS_PROXY
    
    return applianceGetBySp(url, appliance)


def modify_dns_proxy_config(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify the DNS proxy config
    
    Args:
        appliance: Appliance dict object with session
        config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_dns_proxy_config(appliance)
    """
    logger.debug(f"modify_dns_proxy_config(appliance={appliance})")
    
    url = RestURL.DNS_PROXY
    
    payload = {
        "config": config,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_dnsProxy(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure dnsProxy with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_dnsProxy("<redacted-ip>", config)
    """
    logger.info(f"Configuring dnsProxy on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_dnsProxy is a template - customize for your use case")
    return {}

