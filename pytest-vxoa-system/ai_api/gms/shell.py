"""
Shell REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: shell

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_shell_access_setting_orchestrator: Gets shell access setting on Orchestrator
    - set_shell_access_setting_orchestrator: Sets shell access setting on Orchestrator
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


def get_shell_access_setting_orchestrator(
) -> dict:
    """
    Gets shell access setting on Orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.SHELL_SHELLACCESSSETTING
    
    return getGmsRestSession(url)


def set_shell_access_setting_orchestrator(
    shell_access_setting: str,
) -> dict:
    """
    Sets shell access setting on Orchestrator
    
    Args:
        shell_access_setting: Shell Access Setting to be set
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.SHELL_SHELLACCESSSETTING
    
    payload = {
        "shellAccessSetting": shell_access_setting,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_shell(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure shell with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_shell(config, gms)
    """
    logger.info(f"Configuring shell: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_shell is a template - customize for your use case")
    return {}


def create_multiple_shells(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple shells.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_shells(configs, gms)
    """
    logger.info(f"Creating {len(configs)} shell(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_shell(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create shell: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} shell(s)")
    return results

