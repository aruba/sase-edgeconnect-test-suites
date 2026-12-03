"""
Sp Portal REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: spPortal

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_silver_peak_portal_registration: Get Ecorg Portal registration and configuration information
    - configure_silver_peak_portal: Configure Ecorg Portal
    - get_connectivity_status_silver_peak: Get connectivity status of Ecorg Portal
    - get_portal_license: Get portal license details
    - configure_license_request: Configure EC license request
    - get_portal_token_and_licensing: Get portal token and licensing state
    - get_silver_peak_portal_registration_get: Get Ecorg Portal registration information
    - add_register_appliance_with_silver_peak: Register appliance with Ecorg Portal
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


def get_silver_peak_portal_registration(
    appliance: dict,
) -> dict:
    """
    Get Ecorg Portal registration and configuration information
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_silver_peak_portal_registration(appliance)
    """
    logger.debug(f"get_silver_peak_portal_registration(appliance={appliance})")
    
    url = RestURL.SPPORTAL_CONFIG
    
    return applianceGetBySp(url, appliance)


def configure_silver_peak_portal(
    appliance: dict,
    help_enabled: bool,
    primary_ip: str,
    primary_port: int,
) -> dict:
    """
    Configure Ecorg Portal
    
    Args:
        appliance: Appliance dict object with session
        help_enabled: Flag to toggle remote-help feature using websockets.
        primary_ip: Ecorg Portal hostname or ip address. Must be a valid hostname or ip add...
        primary_port: Port number to be used when connecting to Ecorg Portal. Must be a valid...
    
    Returns:
        dict: API response
    
    Example:
        >>> configure_silver_peak_portal(appliance, help_enabled=True, primary_ip="example")
    """
    logger.debug(f"configure_silver_peak_portal(appliance={appliance})")
    
    url = RestURL.SPPORTAL_CONFIG
    
    payload = {
        "helpEnabled": help_enabled,
        "primaryIp": primary_ip,
        "primaryPort": primary_port,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_connectivity_status_silver_peak(
    appliance: dict,
) -> dict:
    """
    Get connectivity status of Ecorg Portal
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_connectivity_status_silver_peak(appliance)
    """
    logger.debug(f"get_connectivity_status_silver_peak(appliance={appliance})")
    
    url = RestURL.SPPORTAL_CONNECTIVITY
    
    return applianceGetBySp(url, appliance)


def get_portal_license(
    appliance: dict,
) -> dict:
    """
    Get portal license details
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_portal_license(appliance)
    """
    logger.debug(f"get_portal_license(appliance={appliance})")
    
    url = RestURL.SP_PORTAL_LICENSE_SUMMARY
    
    return applianceGetBySp(url, appliance)


def configure_license_request(
    appliance: dict,
    license: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Configure EC license request
    
    Args:
        appliance: Appliance dict object with session
        license: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> configure_license_request(appliance)
    """
    logger.debug(f"configure_license_request(appliance={appliance})")
    
    url = RestURL.SPPORTAL_LICENSES_EC
    
    payload = {
        "license": license,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_portal_token_and_licensing(
    appliance: dict,
) -> dict:
    """
    Get portal token and licensing state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_portal_token_and_licensing(appliance)
    """
    logger.debug(f"get_portal_token_and_licensing(appliance={appliance})")
    
    url = RestURL.SPPORTAL_LICENSES_TOKENS
    
    return applianceGetBySp(url, appliance)


def get_silver_peak_portal_registration_get(
    appliance: dict,
) -> dict:
    """
    Get Ecorg Portal registration information
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_silver_peak_portal_registration_get(appliance)
    """
    logger.debug(f"get_silver_peak_portal_registration_get(appliance={appliance})")
    
    url = RestURL.SPPORTAL_REGISTER
    
    return applianceGetBySp(url, appliance)


def add_register_appliance_with_silver_peak(
    appliance: dict,
    account: str = "",
    account_key: str = "",
    group: str = "",
    site: str = "",
) -> dict:
    """
    Register appliance with Ecorg Portal
    
    Args:
        appliance: Appliance dict object with session
        account: No description
        account_key: No description
        group: No description
        site: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_register_appliance_with_silver_peak(appliance)
    """
    logger.debug(f"add_register_appliance_with_silver_peak(appliance={appliance})")
    
    url = RestURL.SPPORTAL_REGISTER
    
    payload = {
        "account": account,
        "accountKey": account_key,
        "group": group,
        "site": site,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_spPortal(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure spPortal with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_spPortal("<redacted-ip>", config)
    """
    logger.info(f"Configuring spPortal on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_spPortal is a template - customize for your use case")
    return {}

