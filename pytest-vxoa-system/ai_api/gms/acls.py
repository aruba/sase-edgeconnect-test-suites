"""
Acls REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: acls

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_access_lists: Get Access lists settings for a specific appliance
    
    Helper Functions:
    - get_acl_by_name: Get ACL by name for a specific appliance
    - get_acl_by_id: Get ACL by ID for a specific appliance
    - acl_exists: Check if ACL exists by name for a specific appliance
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


def get_access_lists(nePk: str, cached: bool = True) -> dict:
    """
    Get Access lists settings
    
    Args:
        nePk: Device key assigned by Orchestrator (e.g., '0.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response containing ACL settings
    """
    logger.debug(f"Retrieving access lists for appliance {nePk} (cached={cached})")
    url = f"{GmsRestURL.ACLS}?nePk={nePk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def get_acl_by_name(name: str, nePk: str, cached: bool = True) -> Optional[Dict[str, Any]]:
    """
    Get ACL by name.
    
    Args:
        name: Name of the ACL to find
        nePk: Device key assigned by Orchestrator (e.g., '0.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: ACL data if found, None otherwise
    
    Example:
        >>> acl = get_acl_by_name("MyACL", "0.NE")
        >>> if acl:
        ...     print(f"ACL ID: {acl.get('id')}, Name: {acl['name']}")
    """
    logger.debug(f"Looking up ACL by name: {name}")
    
    # Get all ACLs and search by name
    all_acls = get_access_lists(nePk=nePk, cached=cached)
    
    # Search logic depends on response structure
    if isinstance(all_acls, list):
        for item in all_acls:
            if isinstance(item, dict) and item.get("name") == name:
                logger.debug(f"Found ACL '{name}' with ID: {item.get('id')}")
                return item
    elif isinstance(all_acls, dict):
        for key, item in all_acls.items():
            if isinstance(item, dict) and item.get("name") == name:
                logger.debug(f"Found ACL '{name}' with key: {key}")
                return item
    
    logger.debug(f"ACL '{name}' not found")
    return None


def get_acl_by_id(acl_id: str, nePk: str, cached: bool = True) -> Optional[Dict[str, Any]]:
    """
    Get ACL by ID.
    
    Args:
        acl_id: ACL ID
        nePk: Device key assigned by Orchestrator (e.g., '0.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: ACL data if found, None otherwise
    
    Example:
        >>> acl = get_acl_by_id("1", "0.NE")
        >>> if acl:
        ...     print(f"Found ACL: {acl.get('name')}")
    """
    logger.debug(f"Looking up ACL by ID: {acl_id}")
    
    all_acls = get_access_lists(nePk=nePk, cached=cached)
    
    # Handle dict response (ID as key)
    if isinstance(all_acls, dict):
        if acl_id in all_acls:
            logger.debug(f"Found ACL with ID '{acl_id}'")
            return all_acls[acl_id]
    # Handle list response (ID as property)
    elif isinstance(all_acls, list):
        for item in all_acls:
            if isinstance(item, dict) and str(item.get("id")) == str(acl_id):
                logger.debug(f"Found ACL with ID '{acl_id}'")
                return item
    
    logger.debug(f"ACL ID '{acl_id}' not found")
    return None


def acl_exists(name: str, nePk: str, cached: bool = True) -> bool:
    """
    Check if ACL exists by name.
    
    Args:
        name: Name to check
        nePk: Device key assigned by Orchestrator (e.g., '0.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        bool: True if exists, False otherwise
    
    Example:
        >>> if acl_exists("MyACL", "0.NE"):
        ...     print("Found it!")
    """
    result = get_acl_by_name(name=name, nePk=nePk, cached=cached)
    exists = result is not None
    logger.debug(f"ACL '{name}' exists: {exists}")
    return exists

