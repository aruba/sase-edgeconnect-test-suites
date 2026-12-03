"""
Nslookup REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: nslookup

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - delete_dns_lookup_cache: Delete DNS lookup cache
    - get_dns_lookup_cache: Get DNS lookup cache
    - get_given_fqdn: Get IP for a given FQDN
    - get_given_fqdn_resolved_using: Get IP for a given FQDN resolved using an appliance interface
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


def delete_dns_lookup_cache(
    appliance: dict,
) -> dict:
    """
    Delete DNS lookup cache
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_dns_lookup_cache(appliance)
    """
    logger.debug(f"delete_dns_lookup_cache(appliance={appliance})")
    
    url = RestURL.NSLOOKUP_CACHE
    
    return applianceRestDeleteBySp(url, appliance)


def get_dns_lookup_cache(
    appliance: dict,
) -> dict:
    """
    Get DNS lookup cache
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dns_lookup_cache(appliance)
    """
    logger.debug(f"get_dns_lookup_cache(appliance={appliance})")
    
    url = RestURL.NSLOOKUP_CACHE
    
    return applianceGetBySp(url, appliance)


def get_given_fqdn(
    appliance: dict,
    fqdn: str,
) -> dict:
    """
    Get IP for a given FQDN
    
    Args:
        appliance: Appliance dict object with session
        fqdn: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_given_fqdn(appliance, fqdn="value")
    """
    logger.debug(f"get_given_fqdn(appliance={appliance}, fqdn={fqdn})")
    
    url = RestURL.NSLOOKUP_FQDN % (fqdn)
    
    return applianceGetBySp(url, appliance)


def get_given_fqdn_resolved_using(
    appliance: dict,
    fqdn: str,
    interface_name: str,
) -> dict:
    """
    Get IP for a given FQDN resolved using an appliance interface
    
    Args:
        appliance: Appliance dict object with session
        fqdn: Path parameter
        interface_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_given_fqdn_resolved_using(appliance, fqdn="value", interface_name="value")
    """
    logger.debug(f"get_given_fqdn_resolved_using(appliance={appliance}, fqdn={fqdn}, interface_name={interface_name})")
    
    url = RestURL.NSLOOKUP_FQDN_INTERFACE_NAME % (fqdn, interface_name)
    
    return applianceGetBySp(url, appliance)