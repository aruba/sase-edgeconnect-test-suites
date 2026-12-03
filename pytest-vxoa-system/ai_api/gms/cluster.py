"""
Cluster REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: cluster

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_cluster_state: Get Cluster State
    - get_cluster_alarm_count: Get Cluster Alarm Count
    - get_cluster_profiles: Get All Cluster Profiles
    - add_cluster_profile: Add Cluster Profile
    - update_cluster_profile: Update Cluster Profile
    - delete_cluster_profile: Delete Cluster Profile
    - get_cluster_profile_mapping: Get All Cluster Profile Mapping
    - add_cluster_profile_mapping_updates: Add Cluster Profile Mapping, Updates only the site mapping in the post data .. existing mapping will remain same
    - add_initialize_appliances_edgeha_cluster: Initialize appliances for EdgeHA cluster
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


def get_cluster_state(
) -> dict:
    """
    Get Cluster State
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER
    
    return getGmsRestSession(url)


def get_cluster_alarm_count(
) -> dict:
    """
    Get Cluster Alarm Count
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_ALARMCOUNT
    
    return getGmsRestSession(url)


def get_cluster_profiles(
) -> dict:
    """
    Get All Cluster Profiles
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILES
    
    return getGmsRestSession(url)


def add_cluster_profile(
    data: dict,
) -> dict:
    """
    Add Cluster Profile
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILES
    
    
    return postGmsRestSession(url, data)


def update_cluster_profile(
    id: str = "",
    name: str = "",
    interface_label: str = "",
    flow_redirection: str = "",
    user_session_sync: str = "",
    wait_time: int = 0,
) -> dict:
    """
    Update Cluster Profile
    
    Args:
        id: Read-Only System Generated ID
        name: Name of cluster profile
        interface_label: Interface / Label Id
        flow_redirection: disabled/secure/clear_text
        user_session_sync: disabled/secure/clear_text
        wait_time: Waittime in seconds ( integer ). Only valid if flow redirection is enabled
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILES
    
    payload = {
        "id": id,
        "name": name,
        "interfaceLabel": interface_label,
        "flowRedirection": flow_redirection,
        "userSessionSync": user_session_sync,
        "waitTime": wait_time,
    }
    
    return putGmsRestSession(url, payload)


def delete_cluster_profile(
) -> dict:
    """
    Delete Cluster Profile
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILES
    
    return deleteGmsRestSession(url)


def get_cluster_profile_mapping(
) -> dict:
    """
    Get All Cluster Profile Mapping
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILEMAPPING
    
    return getGmsRestSession(url)


def add_cluster_profile_mapping_updates(
    data: dict,
) -> dict:
    """
    Add Cluster Profile Mapping, Updates only the site mapping in the post data .. existing mapping will remain same
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_PROFILEMAPPING
    
    
    return putGmsRestSession(url, data)


def add_initialize_appliances_edgeha_cluster(
    data: dict,
) -> dict:
    """
    Initialize appliances for EdgeHA cluster
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CLUSTER_INIT_EDGEHA
    
    
    return postGmsRestSession(url, data)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_cluster(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure cluster with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_cluster(config, gms)
    """
    logger.info(f"Configuring cluster: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_cluster is a template - customize for your use case")
    return {}


def create_multiple_clusters(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple clusters.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_clusters(configs, gms)
    """
    logger.info(f"Creating {len(configs)} cluster(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_cluster(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create cluster: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} cluster(s)")
    return results

