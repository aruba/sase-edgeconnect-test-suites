"""
Mgmt Services REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: mgmtServices

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_management_services_current_appliance: Get the management services data of current appliance.
    - modify_management_services_config_current: Modify the management services config of current appliance.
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


def get_management_services_current_appliance(
    appliance: dict,
) -> dict:
    """
    Get the management services data of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_management_services_current_appliance(appliance)
    """
    logger.debug(f"get_management_services_current_appliance(appliance={appliance})")
    
    url = RestURL.MANAGEMENT_SERVICES
    
    return applianceGetBySp(url, appliance)


def modify_management_services_config_current(
    appliance: dict,
    serviceid: str,
    displayname: str = "",
    srcinf: str = "",
) -> dict:
    """
    Modify the management services config of current appliance.
    
    Args:
        appliance: Appliance dict object with session
        serviceid: Dynamic key: <serviceId>
        displayname: Management service
        srcinf: Interface for Source IP Address
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_management_services_config_current(appliance)
    """
    logger.debug(f"modify_management_services_config_current(appliance={appliance})")
    
    url = RestURL.MANAGEMENT_SERVICES
    
    # Build payload with dynamic key
    data = {
        serviceid: {
            "displayname": displayname,
            "srcinf": srcinf,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_mgmtService(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure mgmtService with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_mgmtService("<redacted-ip>", config)
    """
    logger.info(f"Configuring mgmtService on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_mgmtService is a template - customize for your use case")
    return {}

