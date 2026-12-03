"""
Idps REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: idps

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_events_idps_engine: Gets events of idps engine
    - update_signature_idps_engine: Update signature of idps engine
    - get_state_idps_engine: Gets state of idps engine
    - update_state_idps_engine: Update state of idps engine
    - get_stats_idps_engine: Gets stats of idps engine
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


def get_events_idps_engine(
    appliance: dict,
) -> dict:
    """
    Gets events of idps engine
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_events_idps_engine(appliance)
    """
    logger.debug(f"get_events_idps_engine(appliance={appliance})")
    
    url = RestURL.IDS_EVENTS
    
    return applianceGetBySp(url, appliance)


def update_signature_idps_engine(
    appliance: dict,
    path: str = "",
    version: str = "",
    type: str = "",
    level: str = "",
    checksums: str = "",
    signature_actions: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Update signature of idps engine
    
    Args:
        appliance: Appliance dict object with session
        path: Signature path
        version: Signature version
        type: Signature type
        level: Signature level
        checksums: Signature checksums
        signature_actions: Signature actions
    
    Returns:
        dict: API response
    
    Example:
        >>> update_signature_idps_engine(appliance)
    """
    logger.debug(f"update_signature_idps_engine(appliance={appliance})")
    
    url = RestURL.IDSIPS_SIGNATURE
    
    payload = {
        "path": path,
        "version": version,
        "type": type,
        "level": level,
        "checksums": checksums,
        "signatureActions": signature_actions,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_state_idps_engine(
    appliance: dict,
) -> dict:
    """
    Gets state of idps engine
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_state_idps_engine(appliance)
    """
    logger.debug(f"get_state_idps_engine(appliance={appliance})")
    
    url = RestURL.IDSIPS_STATE
    
    return applianceGetBySp(url, appliance)


def update_state_idps_engine(
    appliance: dict,
    enable: bool,
    mode: str = "",
) -> dict:
    """
    Update state of idps engine
    
    Args:
        appliance: Appliance dict object with session
        enable: enable/disable idsips
        mode: idsips modes
    
    Returns:
        dict: API response
    
    Example:
        >>> update_state_idps_engine(appliance, enable=True)
    """
    logger.debug(f"update_state_idps_engine(appliance={appliance})")
    
    url = RestURL.IDSIPS_STATE
    
    payload = {
        "enable": enable,
        "mode": mode,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_stats_idps_engine(
    appliance: dict,
) -> dict:
    """
    Gets stats of idps engine
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_stats_idps_engine(appliance)
    """
    logger.debug(f"get_stats_idps_engine(appliance={appliance})")
    
    url = RestURL.IDS_STATS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_idp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure idp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_idp("<redacted-ip>", config)
    """
    logger.info(f"Configuring idp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_idp is a template - customize for your use case")
    return {}

