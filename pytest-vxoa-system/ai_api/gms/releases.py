"""
Releases REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: releases

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_releases_orchestrator_and_ecos: Gets all the Releases for orchestrator and ecos
    - get_release_notifications: Get release notifications
    - add_delay_release_notification: Delay a release notification
    - add_dismiss_release_notification: Dismiss a release notification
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


def get_releases_orchestrator_and_ecos(
) -> dict:
    """
    Gets all the Releases for orchestrator and ecos
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.RELEASE
    
    return getGmsRestSession(url)


def get_release_notifications(
) -> dict:
    """
    Get release notifications
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.RELEASE_NOTIFICATIONS
    
    return getGmsRestSession(url)


def add_delay_release_notification(
    delay_by_hours: str,
) -> dict:
    """
    Delay a release notification
    
    Args:
        delay_by_hours: The number of hours to delay the notification by
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.RELEASE_NOTIFICATIONS_DELAY
    
    payload = {
        "delayByHours": delay_by_hours,
    }
    
    return postGmsRestSession(url, payload)


def add_dismiss_release_notification(
) -> dict:
    """
    Dismiss a release notification
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.RELEASE_NOTIFICATIONS_DISMISS
    
    return postGmsRestSession(url, {})


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_release(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure release with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_release(config, gms)
    """
    logger.info(f"Configuring release: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_release is a template - customize for your use case")
    return {}


def create_multiple_releases(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple releases.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_releases(configs, gms)
    """
    logger.info(f"Creating {len(configs)} release(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_release(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create release: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} release(s)")
    return results

