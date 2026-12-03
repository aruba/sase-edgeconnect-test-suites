"""
Stats Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: statsConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_stats_config_this_appliance: Get stats config of this appliance.
    - set_stats_config_this_appliance: Set stats config of this appliance.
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


def get_stats_config_this_appliance(
    appliance: dict,
) -> dict:
    """
    Get stats config of this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_stats_config_this_appliance(appliance)
    """
    logger.debug(f"get_stats_config_this_appliance(appliance={appliance})")
    
    url = RestURL.STATS_CONFIG
    
    return applianceGetBySp(url, appliance)


def set_stats_config_this_appliance(
    appliance: dict,
    app: Dict[str, Any],
    dns: Dict[str, Any],
    flows_csv_enable: bool,
    ip: Dict[str, Any],
    minute_retention: int,
    port: Dict[str, Any],
    vertical_retention: int,
) -> dict:
    """
    Set stats config of this appliance.
    
    Args:
        appliance: Appliance dict object with session
        app: No description
        dns: No description
        flows_csv_enable: Need some description here....
        ip: No description
        minute_retention: The setting of how many minutes of minute stats this appliance will keep
        port: No description
        vertical_retention: The setting of how many days of vertical stats this appliance will keep
    
    Returns:
        dict: API response
    
    Example:
        >>> set_stats_config_this_appliance(appliance, app={...}, dns={...})
    """
    logger.debug(f"set_stats_config_this_appliance(appliance={appliance})")
    
    url = RestURL.STATS_CONFIG
    
    payload = {
        "app": app,
        "dns": dns,
        "flows_csv_enable": flows_csv_enable,
        "ip": ip,
        "minuteRetention": minute_retention,
        "port": port,
        "verticalRetention": vertical_retention,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_statsConfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure statsConfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_statsConfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring statsConfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_statsConfig is a template - customize for your use case")
    return {}

