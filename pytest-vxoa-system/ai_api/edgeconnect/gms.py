"""
Gms REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: gms

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_orchestrators_managing_this_appliance: Get all the Orchestrators managing this appliance
    - update_orchestrator_that_will_manage: Update Orchestrator that will manage this appliance
    - delete_unregister_orchestrator_managing_this_appliance: Unregister an Orchestrator from managing this appliance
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


def get_orchestrators_managing_this_appliance(
    appliance: dict,
) -> dict:
    """
    Get all the Orchestrators managing this appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_orchestrators_managing_this_appliance(appliance)
    """
    logger.debug(f"get_orchestrators_managing_this_appliance(appliance={appliance})")
    
    url = RestURL.GMS_REACHABILITY
    
    return applianceGetBySp(url, appliance)


def update_orchestrator_that_will_manage(
    appliance: dict,
    ip_address: str,
    self: str,
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Update Orchestrator that will manage this appliance
    
    Args:
        appliance: Appliance dict object with session
        ip_address: Dynamic key: <redacted-ip>
        self: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> update_orchestrator_that_will_manage(appliance, self="example")
    """
    logger.debug(f"update_orchestrator_that_will_manage(appliance={appliance})")
    
    url = RestURL.GMS_REACHABILITY
    
    # Build payload with dynamic key
    data = {
        ip_address: {
            "self": self,
            "options": options,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


def delete_unregister_orchestrator_managing_this_appliance(
    appliance: dict,
    gms_ip: str,
) -> dict:
    """
    Unregister an Orchestrator from managing this appliance
    
    Args:
        appliance: Appliance dict object with session
        gms_ip: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_unregister_orchestrator_managing_this_appliance(appliance, gms_ip="value")
    """
    logger.debug(f"delete_unregister_orchestrator_managing_this_appliance(appliance={appliance}, gms_ip={gms_ip})")
    
    url = RestURL.GMS_GMS_IP % (gms_ip)
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_gm(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure gm with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_gm("<redacted-ip>", config)
    """
    logger.info(f"Configuring gm on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_gm is a template - customize for your use case")
    return {}

