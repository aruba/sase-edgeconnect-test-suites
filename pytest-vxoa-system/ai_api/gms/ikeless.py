"""
Ikeless REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: ikeless

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_ikeless_key_material_seed: GET Ikeless key material configuration, seed lifetime, max activation wait time, whether persist seed
    - change_ikeless_key_material_seed: Change Ikeless key material configuration, seed lifetime, max activation wait time, whether persist seed
    - get_udp_ipsec_key_status: Get UDP IPSec key status history on orchestrator
    - get_udp_ipsec_key_status_get: Get UDP IPSec key status for all appliances
    - get_udp_ipsec_key_status_get: Get UDP IPSec key status for an appliances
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


def get_ikeless_key_material_seed(
) -> dict:
    """
    GET Ikeless key material configuration, seed lifetime, max activation wait time, whether persist seed
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IKELESSCONFIG
    
    return getGmsRestSession(url)


def change_ikeless_key_material_seed(
    max_activation_wait_time: float = 0.0,
    persist_seed: bool = False,
    schedule_config: Optional[Dict[str, Any]] = None,
    seed_life_time_duration: float = 0.0,
) -> dict:
    """
    Change Ikeless key material configuration, seed lifetime, max activation wait time, whether persist seed
    
    Args:
        max_activation_wait_time: Max key material activation wait time in seconds
        persist_seed: Whether persist key material on appliance
        schedule_config: No description
        seed_life_time_duration: Key material lifetime in seconds
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IKELESSCONFIG
    
    payload = {
        "maxActivationWaitTime": max_activation_wait_time,
        "persistSeed": persist_seed,
        "scheduleConfig": schedule_config,
        "seedLifeTimeDuration": seed_life_time_duration,
    }
    
    return postGmsRestSession(url, payload)


def get_udp_ipsec_key_status(
) -> dict:
    """
    Get UDP IPSec key status history on orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IKELESSHISTORY
    
    return getGmsRestSession(url)


def get_udp_ipsec_key_status_get(
) -> dict:
    """
    Get UDP IPSec key status for all appliances
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IKELESSSEEDSTATUS
    
    return getGmsRestSession(url)


def get_udp_ipsec_key_status_get(
) -> dict:
    """
    Get UDP IPSec key status for an appliances
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IKELESS_SEEDSTATUS_APPLIANCE
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_ikeles(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure ikeles with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_ikeles(config, gms)
    """
    logger.info(f"Configuring ikeles: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_ikeles is a template - customize for your use case")
    return {}


def create_multiple_ikeless(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple ikeless.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_ikeless(configs, gms)
    """
    logger.info(f"Creating {len(configs)} ikeles(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_ikeles(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create ikeles: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} ikeles(s)")
    return results

