"""
Net Flow REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: netFlow

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_netflow_appliance: Get the netFlow settings on the appliance.
    - add_apply_netflow_appliance: Apply the netFlow settings on the appliance.
    - get_netflow_stats: Get the netFlow stats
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


def get_netflow_appliance(
    appliance: dict,
) -> dict:
    """
    Get the netFlow settings on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_netflow_appliance(appliance)
    """
    logger.debug(f"get_netflow_appliance(appliance={appliance})")
    
    url = RestURL.NETFLOW
    
    return applianceGetBySp(url, appliance)


def add_apply_netflow_appliance(
    appliance: dict,
    active_timeout: int = 0,
    collector_type1: str = "",
    collector_type2: str = "",
    enable: bool = False,
    if_lan_rx: bool = False,
    if_lan_tx: bool = False,
    if_wan_rx: bool = False,
    if_wan_tx: bool = False,
    ipaddr1: str = "",
    ipaddr2: str = "",
    ipfix_tmplt_rfrsh_t: int = 0,
    optional_ies: Optional[Dict[str, Any]] = None,
    port1: int = 0,
    port2: int = 0,
    mask_enable: bool = False,
    mask_ipv4: int = 24,
) -> dict:
    """
    Apply the netFlow settings on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        active_timeout: Specify NetFlow timeout (1..30) mins
        collector_type1: NetFlow or IPFIX collector type
        collector_type2: NetFlow or IPFIX collector type
        enable: No description
        if_lan_rx: No description
        if_lan_tx: No description
        if_wan_rx: No description
        if_wan_tx: No description
        ipaddr1: No description
        ipaddr2: No description
        ipfix_tmplt_rfrsh_t: Specify IPFIX template refresh timeout (1..1440) mins
        optional_ies: No description
        port1: No description
        port2: No description
        mask_enable: Specifies whether to anonymize or not
        mask_ipv4: Defines the masking bit. 0 - Mask All, 8 - /8, 16 - /16, 24 - /24. Default is...
    
    Returns:
        dict: API response
    
    Example:
        >>> add_apply_netflow_appliance(appliance)
    """
    logger.debug(f"add_apply_netflow_appliance(appliance={appliance})")
    
    url = RestURL.NETFLOW
    
    payload = {
        "active_timeout": active_timeout,
        "collector_type1": collector_type1,
        "collector_type2": collector_type2,
        "enable": enable,
        "if_lan_rx": if_lan_rx,
        "if_lan_tx": if_lan_tx,
        "if_wan_rx": if_wan_rx,
        "if_wan_tx": if_wan_tx,
        "ipaddr1": ipaddr1,
        "ipaddr2": ipaddr2,
        "ipfix_tmplt_rfrsh_t": ipfix_tmplt_rfrsh_t,
        "optional_ies": optional_ies,
        "port1": port1,
        "port2": port2,
        "mask_enable": mask_enable,
        "mask_ipv4": mask_ipv4,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_netflow_stats(
    appliance: dict,
) -> dict:
    """
    Get the netFlow stats
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_netflow_stats(appliance)
    """
    logger.debug(f"get_netflow_stats(appliance={appliance})")
    
    url = RestURL.NETFLOWSTAT
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_netFlow(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure netFlow with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_netFlow("<redacted-ip>", config)
    """
    logger.info(f"Configuring netFlow on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_netFlow is a template - customize for your use case")
    return {}

