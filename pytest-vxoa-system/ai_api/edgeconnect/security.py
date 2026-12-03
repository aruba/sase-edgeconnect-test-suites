"""
Security REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: security

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_advanced_security: Get advanced security settings
    - set_advanced_security: Set advanced security settings
    - get_protection_profiles: Get protection profiles
    - set_protection_profiles: Set protection profiles
    - get_reputation: Get IP Reputation
    - get_reputation_status: Get IP Reputation Status
    - get_protection_profile_zoneid: Get protection profile for zoneId
    - delete_protection_profile_zoneid: Delete protection profile for zoneId
    - get_dos_thresholds_status: Get dos thresholds status
    - get_dos_thresholds_status_zoneid: Get dos thresholds status for zoneId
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


def get_advanced_security(
    appliance: dict,
) -> dict:
    """
    Get advanced security settings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_advanced_security(appliance)
    """
    logger.debug(f"get_advanced_security(appliance={appliance})")
    
    url = RestURL.SECURITY_ADVANCED_SETTINGS
    
    return applianceGetBySp(url, appliance)


def set_advanced_security(
    appliance: dict,
    enable_portal_web_socket: bool = False,
    enforce_binary_check: bool = False,
    enforce_csrf_check: bool = False,
    verify_orchestrator_cert: bool = False,
    verify_portal_cert: bool = False,
) -> dict:
    """
    Set advanced security settings
    
    Args:
        appliance: Appliance dict object with session
        enable_portal_web_socket: enable portal websocket
        enforce_binary_check: Enforce Binary verification check
        enforce_csrf_check: Enforce CSRF token check
        verify_orchestrator_cert: Verify orchestrator certificate
        verify_portal_cert: Verify portal certificate
    
    Returns:
        dict: API response
    
    Example:
        >>> set_advanced_security(appliance, enable_portal_web_socket=True)
    """
    logger.debug(f"set_advanced_security(appliance={appliance})")
    
    url = RestURL.SECURITY_ADVANCED_SETTINGS
    
    payload = {
        "enablePortalWebSocket": enable_portal_web_socket,
        "enforceBinaryCheck": enforce_binary_check,
        "enforceCSRFCheck": enforce_csrf_check,
        "verifyOrchestratorCert": verify_orchestrator_cert,
        "verifyPortalCert": verify_portal_cert,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_protection_profiles(
    appliance: dict,
) -> dict:
    """
    Get protection profiles
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_protection_profiles(appliance)
    """
    logger.debug(f"get_protection_profiles(appliance={appliance})")
    
    url = RestURL.FPP_PROTECTION_PROFILES
    
    return applianceGetBySp(url, appliance)


def set_protection_profiles(
    appliance: dict,
    profiles: Optional[List[Dict[str, Any]]] = None,
    profile_maps: Optional[List[Dict[str, Any]]] = None,
) -> dict:
    """
    Set protection profiles
    
    Args:
        appliance: Appliance dict object with session
        profiles: No description
        profile_maps: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_protection_profiles(appliance)
    """
    logger.debug(f"set_protection_profiles(appliance={appliance})")
    
    url = RestURL.FPP_PROTECTION_PROFILES
    
    payload = {
        "profiles": profiles,
        "profileMaps": profile_maps,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_reputation(
    appliance: dict,
) -> dict:
    """
    Get IP Reputation
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_reputation(appliance)
    """
    logger.debug(f"get_reputation(appliance={appliance})")
    
    url = RestURL.SECURITY_DDOS_IP_REPUTATION
    
    return applianceGetBySp(url, appliance)


def get_reputation_status(
    appliance: dict,
    segment: str,
    ip_address: str,
) -> dict:
    """
    Get IP Reputation Status
    
    Args:
        appliance: Appliance dict object with session
        segment: Path parameter
        ip_address: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_reputation_status(appliance, segment="value", ip_address="value")
    """
    logger.debug(f"get_reputation_status(appliance={appliance}, segment={segment}, ip_address={ip_address})")
    
    url = RestURL.SECURITY_DDOS_IP_REPUTATION_STATUS_SEGMENT_IP_ADDRESS % (segment, ip_address)
    
    return applianceGetBySp(url, appliance)


def get_protection_profile_zoneid(
    appliance: dict,
    zone_id: str,
) -> dict:
    """
    Get protection profile for zoneId
    
    Args:
        appliance: Appliance dict object with session
        zone_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_protection_profile_zoneid(appliance, zone_id="value")
    """
    logger.debug(f"get_protection_profile_zoneid(appliance={appliance}, zone_id={zone_id})")
    
    url = RestURL.FPP_PROTECTION_PROFILES_DELETE % (zone_id)
    
    return applianceGetBySp(url, appliance)


def delete_protection_profile_zoneid(
    appliance: dict,
    zone_id: str,
) -> dict:
    """
    Delete protection profile for zoneId
    
    Args:
        appliance: Appliance dict object with session
        zone_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_protection_profile_zoneid(appliance, zone_id="value")
    """
    logger.debug(f"delete_protection_profile_zoneid(appliance={appliance}, zone_id={zone_id})")
    
    url = RestURL.FPP_PROTECTION_PROFILES_DELETE % (zone_id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_dos_thresholds_status(
    appliance: dict,
) -> dict:
    """
    Get dos thresholds status
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dos_thresholds_status(appliance)
    """
    logger.debug(f"get_dos_thresholds_status(appliance={appliance})")
    
    url = RestURL.SECURITY_DDOS_THRESHOLD_STATUS
    
    return applianceGetBySp(url, appliance)


def get_dos_thresholds_status_zoneid(
    appliance: dict,
    zone_id: str,
) -> dict:
    """
    Get dos thresholds status for zoneId
    
    Args:
        appliance: Appliance dict object with session
        zone_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dos_thresholds_status_zoneid(appliance, zone_id="value")
    """
    logger.debug(f"get_dos_thresholds_status_zoneid(appliance={appliance}, zone_id={zone_id})")
    
    url = RestURL.SECURITY_DDOS_THRESHOLD_STATUS_ZONE_ID % (zone_id)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_security(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure security with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_security("<redacted-ip>", config)
    """
    logger.info(f"Configuring security on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_security is a template - customize for your use case")
    return {}

