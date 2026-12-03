"""
Ssl Certs REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: sslCerts

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_post_certificates_appliance: Post the certificates details to appliance
    - get_ssl_certificates_appliance: Get all SSL certificates on the appliance
    - add_post_ssl_certificates_appliance: Post the SSL certificates to the appliance
    - add_push_ssl_certificates_orchestrator_appliance: Push the SSL certificates from Orchestrator to the appliance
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


def add_post_certificates_appliance(
    appliance: dict,
    certificate_data: str,
    key_data: str,
    cert_password: str = "",
    is_pfx_cert: bool = False,
    key_pass_phrase: str = "",
) -> dict:
    """
    Post the certificates details to appliance
    
    Args:
        appliance: Appliance dict object with session
        certificate_data: No description
        key_data: No description
        cert_password: No description
        is_pfx_cert: No description
        key_pass_phrase: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_certificates_appliance(appliance, certificate_data="example", key_data="example")
    """
    logger.debug(f"add_post_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSL_CERT_DATA
    
    payload = {
        "certificateData": certificate_data,
        "keyData": key_data,
        "certPassword": cert_password,
        "isPfxCert": is_pfx_cert,
        "keyPassPhrase": key_pass_phrase,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_ssl_certificates_appliance(
    appliance: dict,
) -> dict:
    """
    Get all SSL certificates on the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_ssl_certificates_appliance(appliance)
    """
    logger.debug(f"get_ssl_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSLCERTS
    
    return applianceGetBySp(url, appliance)


def add_post_ssl_certificates_appliance(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Post the SSL certificates to the appliance
    
    Args:
        appliance: Appliance dict object with session
        config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_ssl_certificates_appliance(appliance)
    """
    logger.debug(f"add_post_ssl_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSLCERTS
    
    payload = {
        "config": config,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_push_ssl_certificates_orchestrator_appliance(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Push the SSL certificates from Orchestrator to the appliance
    
    Args:
        appliance: Appliance dict object with session
        config: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_push_ssl_certificates_orchestrator_appliance(appliance)
    """
    logger.debug(f"add_push_ssl_certificates_orchestrator_appliance(appliance={appliance})")
    
    url = RestURL.SSL_CERTS_PUSH
    
    payload = {
        "config": config,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_sslCert(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure sslCert with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_sslCert("<redacted-ip>", config)
    """
    logger.info(f"Configuring sslCert on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_sslCert is a template - customize for your use case")
    return {}

