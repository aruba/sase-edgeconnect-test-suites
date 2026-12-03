"""
Services REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: services

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_services: Returns all the services
    - add_save_service_list: Save the service list
    - get_returns_third_party_services: Returns all the Third Party Services
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_returns_services(
) -> dict:
    """
    Returns all the services
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OVERLAY_SERVICE
    
    return getGmsRestSession(url)


def add_save_service_list(
    service_1: Optional[Dict[str, Any]] = None,
    service_2: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Save the service list
    
    Args:
        service_1: No description
        service_2: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OVERLAY_SERVICE
    
    payload = {
        "service_1": service_1,
        "service_2": service_2,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_third_party_services(
) -> dict:
    """
    Returns all the Third Party Services
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRDPARTYSERVICES_BIO_SERVICES
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_service(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure service with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_service(config, gms)
    """
    logger.info(f"Configuring service: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_service is a template - customize for your use case")
    return {}


def create_multiple_services(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple services.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_services(configs, gms)
    """
    logger.info(f"Creating {len(configs)} service(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_service(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create service: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} service(s)")
    return results

