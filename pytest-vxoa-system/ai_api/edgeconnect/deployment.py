"""
Deployment REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: deployment

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_deployment: Get the current deployment configuration
    - modify_deployment: Modify the deployment settings
    - add_validate_deployment: validate the deployment settings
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


def get_current_deployment(
    appliance: dict,
) -> dict:
    """
    Get the current deployment configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_deployment(appliance)
    """
    logger.debug(f"get_current_deployment(appliance={appliance})")
    
    url = RestURL.DEPLOYMENT
    
    return applianceGetBySp(url, appliance)


def modify_deployment(
    appliance: dict,
    dp_routes: List[Dict[str, Any]],
    mode_ifs: List[Dict[str, Any]],
    sys_config: Dict[str, Any],
    dhcp_failover: Optional[Dict[str, Any]] = None,
    reboot: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify the deployment settings
    
    Args:
        appliance: Appliance dict object with session
        dp_routes: No description
        mode_ifs: No description
        sys_config: Appliance's system configuration
        dhcp_failover: List of dhcp failover settings configured on the interfaces
        reboot: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_deployment(appliance, dp_routes={...}, mode_ifs={...})
    """
    logger.debug(f"modify_deployment(appliance={appliance})")
    
    url = RestURL.DEPLOYMENT
    
    payload = {
        "dpRoutes": dp_routes,
        "modeIfs": mode_ifs,
        "sysConfig": sys_config,
        "dhcpFailover": dhcp_failover,
        "reboot": reboot,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_validate_deployment(
    appliance: dict,
    dp_routes: List[Dict[str, Any]],
    mode_ifs: List[Dict[str, Any]],
    sys_config: Dict[str, Any],
    dhcp_failover: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    validate the deployment settings
    
    Args:
        appliance: Appliance dict object with session
        dp_routes: No description
        mode_ifs: No description
        sys_config: Appliance's system configuration
        dhcp_failover: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_validate_deployment(appliance, dp_routes={...}, mode_ifs={...})
    """
    logger.debug(f"add_validate_deployment(appliance={appliance})")
    
    url = RestURL.DEPLOYMENT_VALIDATE
    
    payload = {
        "dpRoutes": dp_routes,
        "modeIfs": mode_ifs,
        "sysConfig": sys_config,
        "dhcpFailover": dhcp_failover,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_deployment(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure deployment with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_deployment("<redacted-ip>", config)
    """
    logger.info(f"Configuring deployment on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_deployment is a template - customize for your use case")
    return {}

