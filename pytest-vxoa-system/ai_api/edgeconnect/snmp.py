"""
Snmp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: snmp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_snmp_server_configured: Get the current SNMP server settings configured for your appliance.
    - set_snmp_server_your_appliance: Set the SNMP server settings for your appliance.
    - get_interface_indices_info: Get interface indices info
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


def get_current_snmp_server_configured(
    appliance: dict,
) -> dict:
    """
    Get the current SNMP server settings configured for your appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_snmp_server_configured(appliance)
    """
    logger.debug(f"get_current_snmp_server_configured(appliance={appliance})")
    
    url = RestURL.SNMP
    
    return applianceGetBySp(url, appliance)


def set_snmp_server_your_appliance(
    appliance: dict,
    access: Dict[str, Any],
    auto_launch: bool,
    listen: Dict[str, Any],
    syscontact: str,
    sysdescr: str,
    syslocation: str,
    traps: Dict[str, Any],
    trapsink: Dict[str, Any],
    v3: Dict[str, Any],
) -> dict:
    """
    Set the SNMP server settings for your appliance.
    
    Args:
        appliance: Appliance dict object with session
        access: No description
        auto_launch: Allows the SNMP application to poll this Ecorg appliance.
        listen: No description
        syscontact: No description
        sysdescr: No description
        syslocation: No description
        traps: to configure SNMP trap settings
        trapsink: No description
        v3: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_snmp_server_your_appliance(appliance, access={...}, auto_launch=True)
    """
    logger.debug(f"set_snmp_server_your_appliance(appliance={appliance})")
    
    url = RestURL.SNMP
    
    payload = {
        "access": access,
        "auto_launch": auto_launch,
        "listen": listen,
        "syscontact": syscontact,
        "sysdescr": sysdescr,
        "syslocation": syslocation,
        "traps": traps,
        "trapsink": trapsink,
        "v3": v3,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_interface_indices_info(
    appliance: dict,
) -> dict:
    """
    Get interface indices info
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_interface_indices_info(appliance)
    """
    logger.debug(f"get_interface_indices_info(appliance={appliance})")
    
    url = RestURL.SNMP_IF_INDEX
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_snmp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure snmp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_snmp("<redacted-ip>", config)
    """
    logger.info(f"Configuring snmp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_snmp is a template - customize for your use case")
    return {}

