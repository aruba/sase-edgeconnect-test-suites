"""
Date Time Ntp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: dateTimeNtp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_date_time: Get the current Date/Time settings.
    - update_current_date_time: update the current Date/Time settings.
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


def get_current_date_time(
    appliance: dict,
) -> dict:
    """
    Get the current Date/Time settings.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_date_time(appliance)
    """
    logger.debug(f"get_current_date_time(appliance={appliance})")
    
    url = RestURL.DATETIME
    
    return applianceGetBySp(url, appliance)


def update_current_date_time(
    appliance: dict,
    ntp: Optional[Dict[str, Any]] = None,
    time_tmp: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    update the current Date/Time settings.
    
    Args:
        appliance: Appliance dict object with session
        ntp: NTP sever details
        time_tmp: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> update_current_date_time(appliance)
    """
    logger.debug(f"update_current_date_time(appliance={appliance})")
    
    url = RestURL.DATETIME
    
    payload = {
        "ntp": ntp,
        "timeTmp": time_tmp,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_dateTimeNtp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure dateTimeNtp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_dateTimeNtp("<redacted-ip>", config)
    """
    logger.info(f"Configuring dateTimeNtp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_dateTimeNtp is a template - customize for your use case")
    return {}

