"""
Ssl Ca Certs REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: sslCACerts

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_well_known_certificates: Get a list of well known CA Certificates downloaded from Portal
    - add_validate_ssl_certificate_file: Validate the SSL CA certificate file.
    - get_ssl_certificates_appliance: Get all CA SSL certificates on the appliance
    - add_apply_ssl_certificates_appliance: Apply the CA SSL certificates to the appliance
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


def get_list_well_known_certificates(
    appliance: dict,
) -> dict:
    """
    Get a list of well known CA Certificates downloaded from Portal
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_well_known_certificates(appliance)
    """
    logger.debug(f"get_list_well_known_certificates(appliance={appliance})")
    
    url = RestURL.CA_BUNDLE
    
    return applianceGetBySp(url, appliance)


def add_validate_ssl_certificate_file(
    appliance: dict,
    certificate_data: str,
    is_pfx: bool = False,
    is_ssl_ca_cert: bool = False,
    pass_phrase: str = "",
    password: str = "",
) -> dict:
    """
    Validate the SSL CA certificate file.
    
    Args:
        appliance: Appliance dict object with session
        certificate_data: Certificate data
        is_pfx: To specify whether certificate containing the private key or not
        is_ssl_ca_cert: No description
        pass_phrase: Passphrase for the certificate
        password: Password for the certificate
    
    Returns:
        dict: API response
    
    Example:
        >>> add_validate_ssl_certificate_file(appliance, certificate_data="example", is_pfx=True)
    """
    logger.debug(f"add_validate_ssl_certificate_file(appliance={appliance})")
    
    url = RestURL.SSLCACERTS_VALIDATION
    
    payload = {
        "certificateData": certificate_data,
        "isPFX": is_pfx,
        "isSslCACert": is_ssl_ca_cert,
        "passPhrase": pass_phrase,
        "password": password,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_ssl_certificates_appliance(
    appliance: dict,
) -> dict:
    """
    Get all CA SSL certificates on the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_ssl_certificates_appliance(appliance)
    """
    logger.debug(f"get_ssl_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSLCACERTS
    
    return applianceGetBySp(url, appliance)


def add_apply_ssl_certificates_appliance(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Apply the CA SSL certificates to the appliance
    
    Args:
        appliance: Appliance dict object with session
        config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_apply_ssl_certificates_appliance(appliance)
    """
    logger.debug(f"add_apply_ssl_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSLCACERTS
    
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
    
    url = RestURL.SSL_CA_CERTS_PUSH
    
    payload = {
        "config": config,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_sslCACert(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure sslCACert with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_sslCACert("<redacted-ip>", config)
    """
    logger.info(f"Configuring sslCACert on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_sslCACert is a template - customize for your use case")
    return {}

