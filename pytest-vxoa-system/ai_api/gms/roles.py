"""
Roles REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: roles

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_roles: Get All Roles
    - add_roles: Add Roles
    - get_roles_get: Get All Roles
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


def get_roles(
) -> dict:
    """
    Get All Roles
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ROLES
    
    return getGmsRestSession(url)


def add_roles(
    data: dict,
) -> dict:
    """
    Add Roles
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ROLES
    
    
    return postGmsRestSession(url, data)


def get_roles_get(
) -> dict:
    """
    Get All Roles
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ROLES_NEXTID
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_role(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure role with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_role(config, gms)
    """
    logger.info(f"Configuring role: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_role is a template - customize for your use case")
    return {}


def create_multiple_roles(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple roles.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_roles(configs, gms)
    """
    logger.info(f"Creating {len(configs)} role(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_role(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create role: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} role(s)")
    return results

