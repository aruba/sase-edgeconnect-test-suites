"""
Idps REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: idps

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_idps: Get IDPS configuration
    - set_idps: Set IDPS configuration
    - get_idps_signatures: Get IDPS signatures
    - get_idps_reserved_signatures: Get IDPS reserved signatures
    - get_idps_signatures_diff: Get IDPS signatures diff
    - get_idps_signatures_rules: Get IDPS signatures rules
    - get_idps_signatures_profiles: Get IDPS signatures profiles
    - set_idps_signatures_profiles: Set IDPS signatures profiles
    - get_idps_profile_state: Get IDPS profile state
    - set_idps_profile_state: Set IDPS profile state
    - get_idps_state: Get IDPS state
    - set_idps_state: Set IDPS state
    - get_idps_auto_update_signatures: Get IDPS Auto update signatures state
    - set_idps_auto_update_signatures: Set IDPS Auto update signatures state
    - update_idps_signature_portal: Update IDPS signature from portal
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


def get_idps(
) -> dict:
    """
    Get IDPS configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_CONFIG
    
    return getGmsRestSession(url)


def set_idps(
    schedule: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Set IDPS configuration
    
    Args:
        schedule: Schedule for IDS Signature Download
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_CONFIG
    
    payload = {
        "schedule": schedule,
    }
    
    return putGmsRestSession(url, payload)


def get_idps_signatures(
) -> dict:
    """
    Get IDPS signatures
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_SIGNATURES
    
    return getGmsRestSession(url)


def get_idps_reserved_signatures(
) -> dict:
    """
    Get IDPS reserved signatures
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_RESERVEDSIGNATURE
    
    return getGmsRestSession(url)


def get_idps_signatures_diff(
) -> dict:
    """
    Get IDPS signatures diff
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_SIGNATURES_DIFF
    
    return getGmsRestSession(url)


def get_idps_signatures_rules(
) -> dict:
    """
    Get IDPS signatures rules
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_SIGNATURES_RULES
    
    return getGmsRestSession(url)


def get_idps_signatures_profiles(
) -> dict:
    """
    Get IDPS signatures profiles
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_SIGNATURES_PROFILES
    
    return getGmsRestSession(url)


def set_idps_signatures_profiles(
    data: dict,
) -> dict:
    """
    Set IDPS signatures profiles
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_SIGNATURES_PROFILES
    
    
    return postGmsRestSession(url, data)


def get_idps_profile_state(
) -> dict:
    """
    Get IDPS profile state
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_PROFILE_STATE
    
    return getGmsRestSession(url)


def set_idps_profile_state(
    data: dict,
) -> dict:
    """
    Set IDPS profile state
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_PROFILE_STATE
    
    
    return putGmsRestSession(url, data)


def get_idps_state(
) -> dict:
    """
    Get IDPS state
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_STATE
    
    return getGmsRestSession(url)


def set_idps_state(
    ne_pks: List[str],
    ids: Optional[List[str]] = None,
    disabled: Optional[List[str]] = None,
    ips_lookaside: Optional[List[str]] = None,
    ips_inline: Optional[List[str]] = None,
) -> dict:
    """
    Set IDPS state
    
    Args:
        ne_pks: Combined list of nePks from ids, disabled, ips_lookaside, ips_inline
        ids: List of nePks to enabled ids mode
        disabled: List of nePks to disable ids mode
        ips_lookaside: List of nePks to enable ips_lookaside mode
        ips_inline: List of nePks to enable ips_inline mode
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_STATE
    
    payload = {
        "nePks": ne_pks,
        "ids": ids,
        "disabled": disabled,
        "ips_lookaside": ips_lookaside,
        "ips_inline": ips_inline,
    }
    
    return putGmsRestSession(url, payload)


def get_idps_auto_update_signatures(
) -> dict:
    """
    Get IDPS Auto update signatures state
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_AUTOSIGNATUREUPDATESTATE
    
    return getGmsRestSession(url)


def set_idps_auto_update_signatures(
    auto: str = "",
) -> dict:
    """
    Set IDPS Auto update signatures state
    
    Args:
        auto: Auto update status for IDPS Signature Download
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_AUTOSIGNATUREUPDATESTATE
    
    payload = {
        "auto": auto,
    }
    
    return putGmsRestSession(url, payload)


def update_idps_signature_portal(
) -> dict:
    """
    Update IDPS signature from portal
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.IDS_IPS_UPDATE_SIGNATURES
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_idp(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure idp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_idp(config, gms)
    """
    logger.info(f"Configuring idp: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_idp is a template - customize for your use case")
    return {}


def create_multiple_idps(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple idps.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_idps(configs, gms)
    """
    logger.info(f"Creating {len(configs)} idp(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_idp(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create idp: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} idp(s)")
    return results

