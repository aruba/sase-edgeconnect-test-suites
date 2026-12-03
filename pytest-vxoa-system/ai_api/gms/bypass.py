"""
Bypass REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: bypass

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_bypass_mode_one_appliance: Get bypass mode settings of one appliance in Orchestrator.
    - add_toggles_bypass_mode_only_effective: Toggles bypass mode - only effective on NX appliances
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


def get_bypass_mode_one_appliance(
) -> dict:
    """
    Get bypass mode settings of one appliance in Orchestrator.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.BYPASS
    
    return getGmsRestSession(url)


def add_toggles_bypass_mode_only_effective(
    enable: bool,
    ne_pks: List[str],
) -> dict:
    """
    Toggles bypass mode - only effective on NX appliances
    
    Args:
        enable: bypass flag
        ne_pks: List of Device key Ids assigned by Orchestrator, usually look like '0.NE'
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.BYPASS
    
    payload = {
        "enable": enable,
        "nePks": ne_pks,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_bypas(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure bypas with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_bypas(config, gms)
    """
    logger.info(f"Configuring bypas: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_bypas is a template - customize for your use case")
    return {}


def create_multiple_bypass(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple bypass.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_bypass(configs, gms)
    """
    logger.info(f"Creating {len(configs)} bypas(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_bypas(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create bypas: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} bypas(s)")
    return results

