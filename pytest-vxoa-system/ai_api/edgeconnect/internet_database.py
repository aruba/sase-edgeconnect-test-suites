"""
Internet Database REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: internetDatabase

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_geolocation_multiple_portal: Get geolocation information for a multiple ip's from portal
    - get_geolocation_single_portal: Get geolocation information for a single ip from portal
    - get_service_mapping: Get ip to service id mapping
    - get_service_service_mapping: Get service id to service details mapping
    - get_count_internet_services_this: Get count of internet services on this appliance
    - get_list_unique_countries_internet: Get a list of unique countries in the internet services database
    - get_list_unique_saas_applications: Get a list of unique saas applications in the internet services database
    - get_list_unique_saas_applications_get: Get a list of unique saas applications or organizations in the internet services database
    - get_list_subattributes_template_defined: Get a list of subattributes from the template defined in the portal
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


def get_geolocation_multiple_portal(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get geolocation information for a multiple ip's from portal
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_geolocation_multiple_portal(appliance)
    """
    logger.debug(f"get_geolocation_multiple_portal(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_GEO_LOCATE_IP
    
    
    return appliancePostBySp(url, data, appliance)


def get_geolocation_single_portal(
    appliance: dict,
    ip: str,
) -> dict:
    """
    Get geolocation information for a single ip from portal
    
    Args:
        appliance: Appliance dict object with session
        ip: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_geolocation_single_portal(appliance, ip="value")
    """
    logger.debug(f"get_geolocation_single_portal(appliance={appliance}, ip={ip})")
    
    url = RestURL.INTERNET_DB_GEO_LOCATE_IP_IP % (ip)
    
    return applianceGetBySp(url, appliance)


def get_service_mapping(
    appliance: dict,
) -> dict:
    """
    Get ip to service id mapping
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_service_mapping(appliance)
    """
    logger.debug(f"get_service_mapping(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_IP_TO_SERVICE_ID
    
    return applianceGetBySp(url, appliance)


def get_service_service_mapping(
    appliance: dict,
) -> dict:
    """
    Get service id to service details mapping
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_service_service_mapping(appliance)
    """
    logger.debug(f"get_service_service_mapping(appliance={appliance})")
    
    url = RestURL.SAAS_SERVID_SAASID
    
    return applianceGetBySp(url, appliance)


def get_count_internet_services_this(
    appliance: dict,
) -> dict:
    """
    Get count of internet services on this appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_count_internet_services_this(appliance)
    """
    logger.debug(f"get_count_internet_services_this(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_SERVICE_ID_TO_SAAS_ID_COUNT
    
    return applianceGetBySp(url, appliance)


def get_list_unique_countries_internet(
    appliance: dict,
) -> dict:
    """
    Get a list of unique countries in the internet services database
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_unique_countries_internet(appliance)
    """
    logger.debug(f"get_list_unique_countries_internet(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_SERVICE_ID_TO_SAAS_ID_COUNTRIES
    
    return applianceGetBySp(url, appliance)


def get_list_unique_saas_applications(
    appliance: dict,
) -> dict:
    """
    Get a list of unique saas applications in the internet services database
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_unique_saas_applications(appliance)
    """
    logger.debug(f"get_list_unique_saas_applications(appliance={appliance})")
    
    url = RestURL.SAAS_SERVID_SAASAPP
    
    return applianceGetBySp(url, appliance)


def get_list_unique_saas_applications_get(
    appliance: dict,
) -> dict:
    """
    Get a list of unique saas applications or organizations in the internet services database
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_unique_saas_applications_get(appliance)
    """
    logger.debug(f"get_list_unique_saas_applications_get(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_SERVICE_ID_TO_SAAS_ID_SAAS_ORGS
    
    return applianceGetBySp(url, appliance)


def get_list_subattributes_template_defined(
    appliance: dict,
) -> dict:
    """
    Get a list of subattributes from the template defined in the portal
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_subattributes_template_defined(appliance)
    """
    logger.debug(f"get_list_subattributes_template_defined(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_SERVICE_ID_TO_SAAS_ID_SUB_ATTRIBUTES_TEMPLATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_internetDatabase(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure internetDatabase with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_internetDatabase("<redacted-ip>", config)
    """
    logger.info(f"Configuring internetDatabase on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_internetDatabase is a template - customize for your use case")
    return {}

