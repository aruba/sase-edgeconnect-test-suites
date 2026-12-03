"""
Custom Ca Certs REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: customCaCerts

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_custom_certificates: Get list of all custom CA certificates
    - add_new_update_existing_custom: Add new or update existing custom CA certificate
    - delete_custom_certificate: Delete custom CA certificate
    - add_checks_whether_appliances_can_connect: Checks whether appliances can connect to Portal and Orchestrator using the default or custom CA certificates
    - get_returns_whether_not_appliance_currently: Returns whether or not appliance is currently using custom CA certificate trust store
    - add_enable_disable_custom_certificate_trust: Enable or disable custom CA certificate trust store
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


def get_list_custom_certificates(
    appliance: dict,
) -> dict:
    """
    Get list of all custom CA certificates
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_custom_certificates(appliance)
    """
    logger.debug(f"get_list_custom_certificates(appliance={appliance})")
    
    url = RestURL.CUSTOM_CA_CERT_CERTS
    
    return applianceGetBySp(url, appliance)


def add_new_update_existing_custom(
    appliance: dict,
    cert: str,
    self: str = "",
) -> dict:
    """
    Add new or update existing custom CA certificate
    
    Args:
        appliance: Appliance dict object with session
        cert: The CA Certificate
        self: Alias used to identify the CA Certificate
    
    Returns:
        dict: API response
    
    Example:
        >>> add_new_update_existing_custom(appliance, cert="example")
    """
    logger.debug(f"add_new_update_existing_custom(appliance={appliance})")
    
    url = RestURL.CUSTOM_CA_CERT_CERTS
    
    payload = {
        "cert": cert,
        "self": self,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_custom_certificate(
    appliance: dict,
    alias: str,
) -> dict:
    """
    Delete custom CA certificate
    
    Args:
        appliance: Appliance dict object with session
        alias: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_custom_certificate(appliance, alias="value")
    """
    logger.debug(f"delete_custom_certificate(appliance={appliance}, alias={alias})")
    
    url = RestURL.CUSTOM_CA_CERT_CERTS_ALIAS % (alias)
    
    return applianceRestDeleteBySp(url, appliance)


def add_checks_whether_appliances_can_connect(
    appliance: dict,
    custom: bool,
    certs: Optional[List[str]] = None,
) -> dict:
    """
    Checks whether appliances can connect to Portal and Orchestrator using the default or custom CA certificates
    
    Args:
        appliance: Appliance dict object with session
        custom: Whether to check connectivity using custom CA certificates (true) or the defa...
        certs: The list of custom CA certificates to use if checking connectivity with custo...
    
    Returns:
        dict: API response
    
    Example:
        >>> add_checks_whether_appliances_can_connect(appliance, custom=True)
    """
    logger.debug(f"add_checks_whether_appliances_can_connect(appliance={appliance})")
    
    url = RestURL.CUSTOM_CA_CERT_CONNECTIVITY
    
    payload = {
        "custom": custom,
        "certs": certs,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_whether_not_appliance_currently(
    appliance: dict,
) -> dict:
    """
    Returns whether or not appliance is currently using custom CA certificate trust store
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_whether_not_appliance_currently(appliance)
    """
    logger.debug(f"get_returns_whether_not_appliance_currently(appliance={appliance})")
    
    url = RestURL.CUSTOM_CA_CERT_ENABLE
    
    return applianceGetBySp(url, appliance)


def add_enable_disable_custom_certificate_trust(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Enable or disable custom CA certificate trust store
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_enable_disable_custom_certificate_trust(appliance)
    """
    logger.debug(f"add_enable_disable_custom_certificate_trust(appliance={appliance})")
    
    url = RestURL.CUSTOM_CA_CERT_ENABLE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_customCaCert(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure customCaCert with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_customCaCert("<redacted-ip>", config)
    """
    logger.info(f"Configuring customCaCert on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_customCaCert is a template - customize for your use case")
    return {}
