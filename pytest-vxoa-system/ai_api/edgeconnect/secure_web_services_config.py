"""
Secure Web Services Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: secureWebServicesConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_secure_web_services: Gets secure web services configuration
    - modifies_secure_web_services_attributes: Modifies the secure web services attributes.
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


def get_secure_web_services(
    appliance: dict,
) -> dict:
    """
    Gets secure web services configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_secure_web_services(appliance)
    """
    logger.debug(f"get_secure_web_services(appliance={appliance})")
    
    url = RestURL.SECURE_WEB_SERVICES_CONFIG
    
    return applianceGetBySp(url, appliance)


def modifies_secure_web_services_attributes(
    appliance: dict,
    has_secure_web_services_config: bool = False,
    url_classification_config: Optional[Dict[str, Any]] = None,
    ip_reputation_config: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modifies the secure web services attributes.
    
    Args:
        appliance: Appliance dict object with session
        has_secure_web_services_config: Enables/Disables secure web services feature
        url_classification_config: No description
        ip_reputation_config: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modifies_secure_web_services_attributes(appliance, has_secure_web_services_config=True)
    """
    logger.debug(f"modifies_secure_web_services_attributes(appliance={appliance})")
    
    url = RestURL.SECURE_WEB_SERVICES_CONFIG
    
    payload = {
        "hasSecureWebServicesConfig": has_secure_web_services_config,
        "urlClassificationConfig": url_classification_config,
        "ipReputationConfig": ip_reputation_config,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_secureWebServicesConfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure secureWebServicesConfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_secureWebServicesConfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring secureWebServicesConfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_secureWebServicesConfig is a template - customize for your use case")
    return {}

