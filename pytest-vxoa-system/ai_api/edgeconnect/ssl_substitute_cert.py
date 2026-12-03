"""
Ssl Substitute Cert REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: sslSubstituteCert

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_ssl_substitute_certificates_appliance: Get all SSL Substitute certificates on the appliance.
    - add_apply_ssl_substitute_certificate_appliance: Apply the SSL Substitute certificate to the appliance.
    - add_send_request_administrator_new_certificate: Send request to the administrator for new Certificate
    - create_ssl_substitute_certificate_file: Create the SSL Substitute certificate file.
    - add_export_ssl_substitute_certificate_file: Export the SSL Substitute certificate file.
    - add_validate_ssl_substitute_certificate: Validate the SSL Substitute certificate
    - add_push_ssl_substitute_certificates_orchestrator: Push the SSL Substitute certificates from Orchestrator to the appliance.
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


def get_ssl_substitute_certificates_appliance(
    appliance: dict,
) -> dict:
    """
    Get all SSL Substitute certificates on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_ssl_substitute_certificates_appliance(appliance)
    """
    logger.debug(f"get_ssl_substitute_certificates_appliance(appliance={appliance})")
    
    url = RestURL.SSLSUBSTITUTECERT
    
    return applianceGetBySp(url, appliance)


def add_apply_ssl_substitute_certificate_appliance(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Apply the SSL Substitute certificate to the appliance.
    
    Args:
        appliance: Appliance dict object with session
        config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_apply_ssl_substitute_certificate_appliance(appliance)
    """
    logger.debug(f"add_apply_ssl_substitute_certificate_appliance(appliance={appliance})")
    
    url = RestURL.SSLSUBSTITUTECERT
    
    payload = {
        "config": config,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_send_request_administrator_new_certificate(
    appliance: dict,
) -> dict:
    """
    Send request to the administrator for new Certificate
    
    
    Returns:
        dict: API response
    
    Example:
        >>> add_send_request_administrator_new_certificate(appliance)
    """
    logger.debug(f"add_send_request_administrator_new_certificate(appliance={appliance})")
    
    url = RestURL.SSL_SUBSTITUTE_CERT_BUILTINCERT_GENERATION
    
    return appliancePostBySp(url, {}, appliance)


def create_ssl_substitute_certificate_file(
    appliance: dict,
    subject: str,
    city: str = "",
    country: str = "",
    organization: str = "",
    organizationunit: str = "",
    passphrase: str = "",
    state: str = "",
) -> dict:
    """
    Create the SSL Substitute certificate file.
    
    Args:
        appliance: Appliance dict object with session
        subject: No description
        city: No description
        country: No description
        organization: No description
        organizationunit: No description
        passphrase: No description
        state: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> create_ssl_substitute_certificate_file(appliance, subject="example")
    """
    logger.debug(f"create_ssl_substitute_certificate_file(appliance={appliance})")
    
    url = RestURL.SSLSUBSTITUTECERT_CREATE
    
    payload = {
        "subject": subject,
        "city": city,
        "country": country,
        "organization": organization,
        "organizationunit": organizationunit,
        "passphrase": passphrase,
        "state": state,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_export_ssl_substitute_certificate_file(
    appliance: dict,
    cert_id: str,
    key_passphrase: str,
    export_key: bool = False,
) -> dict:
    """
    Export the SSL Substitute certificate file.
    
    Args:
        appliance: Appliance dict object with session
        cert_id: No description
        key_passphrase: No description
        export_key: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_export_ssl_substitute_certificate_file(appliance, cert_id="example", key_passphrase="<redacted>", export_key=True)
    """
    logger.debug(f"add_export_ssl_substitute_certificate_file(appliance={appliance})")
    
    url = RestURL.SSLSUBSTITUTECERT_EXPORT
    
    payload = {
        "certId": cert_id,
        "keyPassphrase": key_passphrase,
        "exportKey": export_key,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_validate_ssl_substitute_certificate(
    appliance: dict,
    certificate_data: str,
    key_data: str,
    is_pfx: bool = False,
    is_ssl_ca_cert: bool = False,
    pass_phrase: str = "",
    password: str = "",
) -> dict:
    """
    Validate the SSL Substitute certificate
    
    Args:
        appliance: Appliance dict object with session
        certificate_data: Certificate data
        key_data: Key data
        is_pfx: To specify whether certificate containing the private key or not
        is_ssl_ca_cert: No description
        pass_phrase: Passphrase for the certificate
        password: Password for the certificate
    
    Returns:
        dict: API response
    
    Example:
        >>> add_validate_ssl_substitute_certificate(appliance, certificate_data="example", key_data="example", is_pfx=True)
    """
    logger.debug(f"add_validate_ssl_substitute_certificate(appliance={appliance})")
    
    url = RestURL.SSLSUBSTITUTECERT_VALIDATION
    
    payload = {
        "certificateData": certificate_data,
        "keyData": key_data,
        "isPFX": is_pfx,
        "isSslCACert": is_ssl_ca_cert,
        "passPhrase": pass_phrase,
        "password": password,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_push_ssl_substitute_certificates_orchestrator(
    appliance: dict,
    config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Push the SSL Substitute certificates from Orchestrator to the appliance.
    
    Args:
        appliance: Appliance dict object with session
        config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_push_ssl_substitute_certificates_orchestrator(appliance)
    """
    logger.debug(f"add_push_ssl_substitute_certificates_orchestrator(appliance={appliance})")
    
    url = RestURL.SSL_SUBSTITUTE_CERTS_PUSH
    
    payload = {
        "config": config,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_sslSubstituteCert(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure sslSubstituteCert with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_sslSubstituteCert("<redacted-ip>", config)
    """
    logger.info(f"Configuring sslSubstituteCert on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_sslSubstituteCert is a template - customize for your use case")
    return {}

