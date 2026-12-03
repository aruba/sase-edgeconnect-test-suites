"""
Sys Limits REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: sysLimits

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_system_limits: Get appliance's system limits configuration data.
    - set_appliance_system_limits: Set appliance's system limits configuration.
    - get_specific_system_limits_attribute: Get a specific system limits attribute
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


def get_appliance_system_limits(
    appliance: dict,
) -> dict:
    """
    Get appliance's system limits configuration data.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_system_limits(appliance)
    """
    logger.debug(f"get_appliance_system_limits(appliance={appliance})")
    
    url = RestURL.SYS_LIMITS
    
    return applianceGetBySp(url, appliance)


def set_appliance_system_limits(
    appliance: dict,
    cifs_flows: Optional[Dict[str, Any]] = None,
    limits_locked: bool = False,
    nm_size: Optional[Dict[str, Any]] = None,
    ids_mem_size: Optional[Dict[str, Any]] = None,
    required_mem_size: Optional[Dict[str, Any]] = None,
    ssl_flows: Optional[Dict[str, Any]] = None,
    system_bw: Optional[Dict[str, Any]] = None,
    total_flows: Optional[Dict[str, Any]] = None,
    tunnels: Optional[Dict[str, Any]] = None,
    sws_url: Optional[Dict[str, Any]] = None,
    sws_ip: Optional[Dict[str, Any]] = None,
    sws_cloud_qry: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Set appliance's system limits configuration.
    
    Args:
        appliance: Appliance dict object with session
        cifs_flows: No description
        limits_locked: Permanently lock system limits configuration by setting this property to true...
        nm_size: No description
        ids_mem_size: No description
        required_mem_size: No description
        ssl_flows: No description
        system_bw: No description
        total_flows: No description
        tunnels: No description
        sws_url: No description
        sws_ip: No description
        sws_cloud_qry: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_appliance_system_limits(appliance)
    """
    logger.debug(f"set_appliance_system_limits(appliance={appliance})")
    
    url = RestURL.SYS_LIMITS
    
    payload = {
        "cifsFlows": cifs_flows,
        "limitsLocked": limits_locked,
        "nmSize": nm_size,
        "idsMemSize": ids_mem_size,
        "requiredMemSize": required_mem_size,
        "sslFlows": ssl_flows,
        "systemBw": system_bw,
        "totalFlows": total_flows,
        "tunnels": tunnels,
        "swsURL": sws_url,
        "swsIP": sws_ip,
        "swsCloudQry": sws_cloud_qry,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_specific_system_limits_attribute(
    appliance: dict,
    attribute: str,
) -> dict:
    """
    Get a specific system limits attribute
    
    Args:
        appliance: Appliance dict object with session
        attribute: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_system_limits_attribute(appliance, attribute="value")
    """
    logger.debug(f"get_specific_system_limits_attribute(appliance={appliance}, attribute={attribute})")
    
    url = RestURL.SYS_LIMITS_ATTRIBUTE % (attribute)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_sysLimit(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure sysLimit with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_sysLimit("<redacted-ip>", config)
    """
    logger.info(f"Configuring sysLimit on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_sysLimit is a template - customize for your use case")
    return {}

