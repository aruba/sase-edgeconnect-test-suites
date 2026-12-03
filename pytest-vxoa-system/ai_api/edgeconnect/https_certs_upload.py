"""
Https Certs Upload REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: httpsCertsUpload

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_certificate_info: Get the certificate info
    - set_certificate_info: Set the certificate info
    - add_validate_certificate_file_and_key: Validate the certificate file and key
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


def get_certificate_info(
    appliance: dict,
) -> dict:
    """
    Get the certificate info
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_certificate_info(appliance)
    """
    logger.debug(f"get_certificate_info(appliance={appliance})")
    
    url = RestURL.HTTPSCERTIFICATE_CONFIG
    
    return applianceGetBySp(url, appliance)


def set_certificate_info(
    appliance: dict,
    certificate_data: str,
    key_data: str,
    chain: str = "",
    key_pass_phrase: str = "",
    srvr_cert_label: str = "",
) -> dict:
    """
    Set the certificate info
    
    Args:
        appliance: Appliance dict object with session
        certificate_data: No description
        key_data: No description
        chain: No description
        key_pass_phrase: No description
        srvr_cert_label: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_certificate_info(appliance, certificate_data="example", key_data="example")
    """
    logger.debug(f"set_certificate_info(appliance={appliance})")
    
    url = RestURL.HTTPSCERTIFICATE_CONFIG
    
    payload = {
        "certificateData": certificate_data,
        "keyData": key_data,
        "chain": chain,
        "keyPassPhrase": key_pass_phrase,
        "srvr_cert_label": srvr_cert_label,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_validate_certificate_file_and_key(
    appliance: dict,
    certificate_data: str,
    key_data: str,
    chain: str = "",
    key_pass_phrase: str = "",
    srvr_cert_label: str = "",
) -> dict:
    """
    Validate the certificate file and key
    
    Args:
        appliance: Appliance dict object with session
        certificate_data: No description
        key_data: No description
        chain: No description
        key_pass_phrase: No description
        srvr_cert_label: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_validate_certificate_file_and_key(appliance, certificate_data="example", key_data="example")
    """
    logger.debug(f"add_validate_certificate_file_and_key(appliance={appliance})")
    
    url = RestURL.HTTPSCERTIFICATE_DATA
    
    payload = {
        "certificateData": certificate_data,
        "keyData": key_data,
        "chain": chain,
        "keyPassPhrase": key_pass_phrase,
        "srvr_cert_label": srvr_cert_label,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_httpsCertsUpload(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure httpsCertsUpload with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_httpsCertsUpload("<redacted-ip>", config)
    """
    logger.info(f"Configuring httpsCertsUpload on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_httpsCertsUpload is a template - customize for your use case")
    return {}

