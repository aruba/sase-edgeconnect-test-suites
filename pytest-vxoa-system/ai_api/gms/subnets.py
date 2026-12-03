"""
Subnets REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: subnets

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - add_this_api_obsolete: This API is obsolete
    - get_discovered_appliance_subnets: Get a discovered appliance's subnets information
    - configure_appliance_subnet_sharing_options: Configure appliance's subnet sharing options
    - get_appliance_subnets: Get an appliance's subnets information
    - get_appliance_subnets_vrfs: Get appliance's subnets information for all the VRFs
    
    Helper Functions:
    - configure_subnet: Configure subnet wrapper
    - create_multiple_subnets: Create multiple subnets in batch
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


def add_this_api_obsolete(
    ipv4: Dict[str, Any],
) -> dict:
    """
    This API is obsolete.
    
    Args:
        ipv4: No description
    
    Returns:
        dict: API response
    """
    logger.warning("Using obsolete API: add_this_api_obsolete")
    url = GmsRestURL.SUBNETS_CONFIGURED
    
    payload = {
        "ipv4": ipv4,
    }
    
    return postGmsRestSession(url, payload)


def get_discovered_appliance_subnets(portal_object_id: str) -> dict:
    """
    Get a discovered appliance's subnets information.
    
    Args:
        portal_object_id: Portal object ID of the discovered appliance
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving discovered appliance subnets for {portal_object_id}")
    url = f"{GmsRestURL.SUBNETS_FORDISCOVERED}?portalObjectId={portal_object_id}"
    
    return getGmsRestSession(url)


def configure_appliance_subnet_sharing_options(
    ne_pk: str,
    auto_subnet: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Configure appliance's subnet sharing options.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        auto_subnet: Auto Subnet
    
    Returns:
        dict: API response
    """
    logger.info(f"Configuring appliance subnet sharing options for {ne_pk}")
    url = f"{GmsRestURL.SUBNETS_SET_SUBNET_SHARING_OPTIONS}?nePk={ne_pk}"
    
    payload = {
        "auto_subnet": auto_subnet,
    }
    
    return postGmsRestSession(url, payload)


def get_appliance_subnets(ne_pk: str, cached: bool = True) -> dict:
    """
    Get an appliance's subnets information.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving appliance subnets for {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.SUBNETS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_appliance_subnets_vrfs(ne_pk: str, cached: bool = True) -> dict:
    """
    Get appliance's subnets information for all the VRFs.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving appliance subnets for all VRFs on {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.SUBNETS_ALL}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_subnet(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure subnet with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_subnet(config, gms)
    """
    logger.info(f"Configuring subnet: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_subnet is a template - customize for your use case")
    return {}


def create_multiple_subnets(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple subnets.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_subnets(configs, gms)
    """
    logger.info(f"Creating {len(configs)} subnet(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_subnet(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create subnet: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} subnet(s)")
    return results

