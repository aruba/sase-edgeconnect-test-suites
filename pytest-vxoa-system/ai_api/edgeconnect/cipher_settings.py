"""
Cipher Settings REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: cipherSettings

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_active_profile_orchestrator_will_pushed: The active profile details from Orchestrator will be pushed to appliance. 
    - get_returns_active_values_current_cipher: Returns the active values for the current cipher settings.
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


def add_active_profile_orchestrator_will_pushed(
    appliance: dict,
    tls: Optional[Dict[str, Any]] = None,
    tunnel: Optional[Dict[str, Any]] = None,
    ssh: Optional[Dict[str, Any]] = None,
    certificate: Optional[Dict[str, Any]] = None,
    snmp: Optional[Dict[str, Any]] = None,
    ntp: Optional[Dict[str, Any]] = None,
    cluster: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    The active profile details from Orchestrator will be pushed to appliance. 
    
    Args:
        appliance: Appliance dict object with session
        tls: TLS details
        tunnel: Tunnel details
        ssh: TLS details
        certificate: TLS details
        snmp: TLS details
        ntp: NTP details
        cluster: Cluster data
    
    Returns:
        dict: API response
    
    Example:
        >>> add_active_profile_orchestrator_will_pushed(appliance)
    """
    logger.debug(f"add_active_profile_orchestrator_will_pushed(appliance={appliance})")
    
    url = RestURL.CIPHER_SETTINGS
    
    payload = {
        "tls": tls,
        "tunnel": tunnel,
        "ssh": ssh,
        "certificate": certificate,
        "snmp": snmp,
        "ntp": ntp,
        "cluster": cluster,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_active_values_current_cipher(
    appliance: dict,
) -> dict:
    """
    Returns the active values for the current cipher settings.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_active_values_current_cipher(appliance)
    """
    logger.debug(f"get_returns_active_values_current_cipher(appliance={appliance})")
    
    url = RestURL.CIPHER_SETTINGS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_cipherSetting(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure cipherSetting with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_cipherSetting("<redacted-ip>", config)
    """
    logger.info(f"Configuring cipherSetting on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_cipherSetting is a template - customize for your use case")
    return {}

