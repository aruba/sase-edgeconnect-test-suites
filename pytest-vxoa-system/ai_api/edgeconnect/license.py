"""
License REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: license

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_license_key_and: Get appliance license key and its validity
    - set_license_key: Set license key
    - delete_license_token_appliance: Delete license token on appliance.
    - add_validate_license_key: Validate a license key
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


def get_appliance_license_key_and(
    appliance: dict,
) -> dict:
    """
    Get appliance license key and its validity
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_license_key_and(appliance)
    """
    logger.debug(f"get_appliance_license_key_and(appliance={appliance})")
    
    url = RestURL.LICENSE
    
    return applianceGetBySp(url, appliance)


def set_license_key(
    appliance: dict,
    license_key: str,
) -> dict:
    """
    Set license key
    
    Args:
        appliance: Appliance dict object with session
        license_key: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_license_key(appliance, license_key="example")
    """
    logger.debug(f"set_license_key(appliance={appliance})")
    
    url = RestURL.LICENSE
    
    payload = {
        "licenseKey": license_key,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_license_token_appliance(
    appliance: dict,
) -> dict:
    """
    Delete license token on appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_license_token_appliance(appliance)
    """
    logger.debug(f"delete_license_token_appliance(appliance={appliance})")
    
    url = RestURL.LICENSE_TOKEN
    
    return applianceRestDeleteBySp(url, appliance)


def add_validate_license_key(
    appliance: dict,
    license_key: str,
) -> dict:
    """
    Validate a license key
    
    Args:
        appliance: Appliance dict object with session
        license_key: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_validate_license_key(appliance, license_key="example")
    """
    logger.debug(f"add_validate_license_key(appliance={appliance})")
    
    url = RestURL.LICENSE_VALIDATION
    
    payload = {
        "licenseKey": license_key,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_license(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure license with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_license("<redacted-ip>", config)
    """
    logger.info(f"Configuring license on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_license is a template - customize for your use case")
    return {}

