"""
Bfd REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: bfd

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_bfd_global_level: Get appliance BFD global level configuration data for all VRFs.
    - get_appliance_bfd_global_level_get: Get appliance BFD global level configuration data for specific VRF.
    - set_appliance_bfd_global_level: Set appliance's BFD global level configuration data for specific VRF. Recommended values for Interval: 900 ms and Detection Mutliplier: 5
    - get_appliance_bfd_state_vrfs: Get appliance BFD state information for all VRFs.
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


def get_appliance_bfd_global_level(
    appliance: dict,
) -> dict:
    """
    Get appliance BFD global level configuration data for all VRFs.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_bfd_global_level(appliance)
    """
    logger.debug(f"get_appliance_bfd_global_level(appliance={appliance})")
    
    url = RestURL.BFD_CONFIG_VRFS
    
    return applianceGetBySp(url, appliance)


def get_appliance_bfd_global_level_get(
    appliance: dict,
    vrf_id: str,
) -> dict:
    """
    Get appliance BFD global level configuration data for specific VRF.
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_bfd_global_level_get(appliance, vrf_id="value")
    """
    logger.debug(f"get_appliance_bfd_global_level_get(appliance={appliance}, vrf_id={vrf_id})")
    
    url = RestURL.BFD_CONFIG % (vrf_id)
    
    return applianceGetBySp(url, appliance)


def set_appliance_bfd_global_level(
    appliance: dict,
    vrf_id: str,
    enable: bool = False,
    detect_multiplier: int = 0,
    min_rx_interval: int = 0,
    min_tx_interval: int = 0,
) -> dict:
    """
    Set appliance's BFD global level configuration data for specific VRF. Recommended values for Interval: 900 ms and Detection Mutliplier: 5
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: Path parameter
        enable: Flag to enable/disable BFD
        detect_multiplier: Detect Multiplier (3 - 10)
        min_rx_interval: Min Rx Interval (Should be in range 300 - 5000) milliseconds
        min_tx_interval: Min Tx Interval (Should be in range 300 - 5000) milliseconds
    
    Returns:
        dict: API response
    
    Example:
        >>> set_appliance_bfd_global_level(appliance, vrf_id="value", enable=True)
    """
    logger.debug(f"set_appliance_bfd_global_level(appliance={appliance}, vrf_id={vrf_id})")
    
    url = RestURL.BFD_CONFIG % (vrf_id)
    
    payload = {
        "enable": enable,
        "detectMultiplier": detect_multiplier,
        "minRxInterval": min_rx_interval,
        "minTxInterval": min_tx_interval,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_appliance_bfd_state_vrfs(
    appliance: dict,
) -> dict:
    """
    Get appliance BFD state information for all VRFs.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_bfd_state_vrfs(appliance)
    """
    logger.debug(f"get_appliance_bfd_state_vrfs(appliance={appliance})")
    
    url = RestURL.BFD_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_bfd(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure bfd with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_bfd("<redacted-ip>", config)
    """
    logger.info(f"Configuring bfd on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_bfd is a template - customize for your use case")
    return {}

