"""
Banners REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: banners

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_login_banner_and: Get the current login banner and message of the day.
    - modify_current_login_banner_and: Modify the current login banner and message of the day.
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


def get_current_login_banner_and(
    appliance: dict,
) -> dict:
    """
    Get the current login banner and message of the day.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_login_banner_and(appliance)
    """
    logger.debug(f"get_current_login_banner_and(appliance={appliance})")
    
    url = RestURL.BANNERS
    
    return applianceGetBySp(url, appliance)


def modify_current_login_banner_and(
    appliance: dict,
    issue: str = "",
    motd: str = "",
) -> dict:
    """
    Modify the current login banner and message of the day.
    
    Args:
        appliance: Appliance dict object with session
        issue: Login banner
        motd: Message of the day
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_login_banner_and(appliance)
    """
    logger.debug(f"modify_current_login_banner_and(appliance={appliance})")
    
    url = RestURL.BANNERS
    
    payload = {
        "issue": issue,
        "motd": motd,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_banner(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure banner with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_banner("<redacted-ip>", config)
    """
    logger.info(f"Configuring banner on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_banner is a template - customize for your use case")
    return {}

