"""
Session Affinity Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: SessionAffinityConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - set_session_affinity_config: set session affinity config
    - get_returns_session_affinity: returns session affinity configuration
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


def set_session_affinity_config(
    appliance: dict,
    session_affinity_timeout: int,
) -> dict:
    """
    set session affinity config
    
    Args:
        appliance: Appliance dict object with session
        session_affinity_timeout: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_session_affinity_config(appliance, session_affinity_timeout=100)
    """
    logger.debug(f"set_session_affinity_config(appliance={appliance})")
    
    url = RestURL.SESSION_AFFINITY_CONFIG
    
    payload = {
        "sessionAffinityTimeout": session_affinity_timeout,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_session_affinity(
    appliance: dict,
) -> dict:
    """
    returns session affinity configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_session_affinity(appliance)
    """
    logger.debug(f"get_returns_session_affinity(appliance={appliance})")
    
    url = RestURL.SESSION_AFFINITY_CONFIG
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_SessionAffinityConfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure SessionAffinityConfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_SessionAffinityConfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring SessionAffinityConfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_SessionAffinityConfig is a template - customize for your use case")
    return {}

