"""
Group REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: group

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - add_new_group: Add new group
    - get_root_group: Get root group
    - delete_group: Delete a group
    - get_single_group: Get a single group
    - update_group: Update a group
    
    Helper Functions:
    - configure_group: Configure group wrapper
    - create_multiple_groups: Create multiple groups in batch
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


def add_new_group(
    name: str,
    parent_id: str,
    background_image: str = "",
) -> dict:
    """
    Add new group
    
    Args:
        name: Unique group name
        parent_id: Primary key of parent group. Like '10.Network'
        background_image: image filename
    
    Returns:
        dict: API response
    """
    logger.info(f"Adding new group '{name}' under parent '{parent_id}'")
    url = GmsRestURL.GMS_GROUP_NEW
    
    payload = {
        "name": name,
        "parentId": parent_id,
        "backgroundImage": background_image,
    }
    
    return postGmsRestSession(url, payload)


def get_root_group() -> dict:
    """
    Get root group
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving root group")
    url = GmsRestURL.GMS_GROUP_ROOT
    
    return getGmsRestSession(url)


def delete_group(group_id: str) -> dict:
    """
    Delete a group.
    
    Args:
        group_id: Group primary key (e.g., '10.Network')
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting group {group_id}")
    url = f"{GmsRestURL.GMS_GROUP}?id={group_id}"
    
    return deleteGmsRestSession(url)


def get_single_group(group_id: str) -> dict:
    """
    Get a single group.
    
    Args:
        group_id: Group primary key (e.g., '10.Network')
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving single group {group_id}")
    url = f"{GmsRestURL.GMS_GROUP}?id={group_id}"
    
    return getGmsRestSession(url)


def update_group(
    id: str,
    name: str,
    background_image: str = "",
) -> dict:
    """
    Update a group
    
    Args:
        id: Primarky key. Like '10.Network'
        name: Unique group name
        background_image: Optional image filename
    
    Returns:
        dict: API response
    """
    logger.info(f"Updating group '{id}' with name '{name}'")
    url = GmsRestURL.GMS_GROUP
    
    payload = {
        "id": id,
        "name": name,
        "backgroundImage": background_image,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_group(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure group with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_group(config, gms)
    """
    logger.info(f"Configuring group: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_group is a template - customize for your use case")
    return {}


def create_multiple_groups(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple groups.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_groups(configs, gms)
    """
    logger.info(f"Creating {len(configs)} group(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_group(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create group: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} group(s)")
    return results

