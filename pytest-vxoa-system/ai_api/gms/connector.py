"""
Connector REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: connector

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - retrieve_connector_images_orchestrator: Retrieve connector images from orchestrator
    - get_initiate_request_refresh_connector_images: Initiate a request to refresh connector images from portal
    - retrieve_connector_images_refresh_status: Retrieve connector images refresh status
    - retrieve_connector: Retrieve connector details
    - create_upgrades_connectors: Creates/Upgrades connectors
    - delete_connector: Deletes connector
    - retrieve_connector_get: Retrieve connector details
    - retrieve_list_pool_configured_connector: Retrieve list of pool configured for connector
    - create_new_pool: Creates new pool configuration
    - update_pool_given: Updates pool configuration for the given id
    - delete_deleted_pool_given: Deleted pool configuration for the given id
    - get_provides_connector_loopback_given_appliance: Provides connector loopback details for the given appliance id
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


def retrieve_connector_images_orchestrator(
) -> dict:
    """
    Retrieve connector images from orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_IMAGE
    
    return getGmsRestSession(url)


def get_initiate_request_refresh_connector_images(
) -> dict:
    """
    Initiate a request to refresh connector images from portal
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_IMAGE_REFRESH
    
    return getGmsRestSession(url)


def retrieve_connector_images_refresh_status(
) -> dict:
    """
    Retrieve connector images refresh status
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_IMAGE_REFRESH_STATUS
    
    return getGmsRestSession(url)


def retrieve_connector(
) -> dict:
    """
    Retrieve connector details
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR
    
    return getGmsRestSession(url)


def create_upgrades_connectors(
    option: str = "",
    image: str = "",
) -> dict:
    """
    Creates/Upgrades connectors
    
    Args:
        option: Action to be performed
        image: Axis image to be installed. This is mandatory when option is 'download'
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR
    
    payload = {
        "option": option,
        "image": image,
    }
    
    return postGmsRestSession(url, payload)


def delete_connector(
) -> dict:
    """
    Deletes connector
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR
    
    return deleteGmsRestSession(url)


def retrieve_connector_get(
) -> dict:
    """
    Retrieve connector details
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR_STATUS
    
    return getGmsRestSession(url)


def retrieve_list_pool_configured_connector(
) -> dict:
    """
    Retrieve list of pool configured for connector
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR_POOL
    
    return getGmsRestSession(url)


def create_new_pool(
    segment: int,
    region: int,
    label: str,
    zone: int,
    role: int,
    ip_supernet: str,
) -> dict:
    """
    Creates new pool configuration
    
    Args:
        segment: Segment id to be associated to the pool
        region: Region id to be associated to the pool
        label: Label id to be associated to the pool
        zone: zone id to be associated to the pool
        role: role id to be associated to the pool
        ip_supernet: ip supernet/mask to be associate to the pool
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR_POOL
    
    payload = {
        "segment": segment,
        "region": region,
        "label": label,
        "zone": zone,
        "role": role,
        "ipSupernet": ip_supernet,
    }
    
    return postGmsRestSession(url, payload)


def update_pool_given(
    segment: int,
    region: int,
    label: str,
    zone: int,
    role: int,
    ip_supernet: str,
) -> dict:
    """
    Updates pool configuration for the given id
    
    Args:
        segment: Segment id to be associated to the pool
        region: Region id to be associated to the pool
        label: Label id to be associated to the pool
        zone: zone id to be associated to the pool
        role: role id to be associated to the pool
        ip_supernet: ip supernet/mask to be associate to the pool
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR_POOL
    
    payload = {
        "segment": segment,
        "region": region,
        "label": label,
        "zone": zone,
        "role": role,
        "ipSupernet": ip_supernet,
    }
    
    return putGmsRestSession(url, payload)


def delete_deleted_pool_given(
) -> dict:
    """
    Deleted pool configuration for the given id
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_CONNECTOR_POOL
    
    return deleteGmsRestSession(url)


def get_provides_connector_loopback_given_appliance(
) -> dict:
    """
    Provides connector loopback details for the given appliance id
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.THIRD_PARTY_SERVICES_SSE_INTERFACES
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_connector(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure connector with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_connector(config, gms)
    """
    logger.info(f"Configuring connector: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_connector is a template - customize for your use case")
    return {}


def create_multiple_connectors(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple connectors.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_connectors(configs, gms)
    """
    logger.info(f"Creating {len(configs)} connector(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_connector(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create connector: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} connector(s)")
    return results

