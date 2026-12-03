"""
Ip Objects REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: ipObjects

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - retrieve_address_groups_hash: Retrieves the address groups hash.
    - add_trigger_address_groups_file_processing: Trigger address groups file processing.
    - retrieve_service_groups_hash: Retrieves the service groups hash.
    - add_trigger_service_groups_file_processing: Trigger service groups file processing.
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


def retrieve_address_groups_hash(
    appliance: dict,
) -> dict:
    """
    Retrieves the address groups hash.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_address_groups_hash(appliance)
    """
    logger.debug(f"retrieve_address_groups_hash(appliance={appliance})")
    
    url = RestURL.IP_OBJECTS_ADDRESS_GROUP
    
    return applianceGetBySp(url, appliance)


def add_trigger_address_groups_file_processing(
    appliance: dict,
    hash: str,
) -> dict:
    """
    Trigger address groups file processing.
    
    Args:
        appliance: Appliance dict object with session
        hash: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_trigger_address_groups_file_processing(appliance, hash="example")
    """
    logger.debug(f"add_trigger_address_groups_file_processing(appliance={appliance})")
    
    url = RestURL.IP_OBJECTS_ADDRESS_GROUP
    
    payload = {
        "hash": hash,
    }
    
    return appliancePostBySp(url, payload, appliance)


def retrieve_service_groups_hash(
    appliance: dict,
) -> dict:
    """
    Retrieves the service groups hash.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_service_groups_hash(appliance)
    """
    logger.debug(f"retrieve_service_groups_hash(appliance={appliance})")
    
    url = RestURL.IP_OBJECTS_SERVICE_GROUP
    
    return applianceGetBySp(url, appliance)


def add_trigger_service_groups_file_processing(
    appliance: dict,
    hash: str,
) -> dict:
    """
    Trigger service groups file processing.
    
    Args:
        appliance: Appliance dict object with session
        hash: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_trigger_service_groups_file_processing(appliance, hash="example")
    """
    logger.debug(f"add_trigger_service_groups_file_processing(appliance={appliance})")
    
    url = RestURL.IP_OBJECTS_SERVICE_GROUP
    
    payload = {
        "hash": hash,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_ipObject(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure ipObject with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_ipObject("<redacted-ip>", config)
    """
    logger.info(f"Configuring ipObject on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_ipObject is a template - customize for your use case")
    return {}

