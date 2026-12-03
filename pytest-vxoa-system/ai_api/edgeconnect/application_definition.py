"""
Application Definition REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: applicationDefinition

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_search_application_based_pattern_and: Search application based on pattern and limit
    - get_application_groups: Get application groups
    - get_hash_code_application_groups: Get the hash code for application groups
    - get_hash_code_application_names: Get the hash code for application names
    - get_current_application_definition_compound: Get the current application definition for Compound rules
    - get_hash_code_application_definition: Get the hash code for application definition for Compound rules
    - get_current_application_definition_domain: Get the current application definition for Domain Name
    - get_hash_code_application_definition_get: Get the hash code for application definition for Domain Name
    - get_application_definition_intelligence_portal: Get application definition data for IP Intelligence from portal
    - get_timestamp_application_definition_intelligence: Get the timestamp for application definition for IP Intelligence
    - get_current_application_definition_meter: Get the current application definition for Meter Flow
    - get_hash_code_application_definition_get: Get the hash code for application definition for Meter Flow
    - get_current_application_definition_protocol: Get the current application definition for IP Protocol, TCP Port, UDP Port
    - get_hash_code_application_definition_get: Get the hash code for application definition for IP Protocol, TCP Port, UDP Port
    - get_hash_code_application_definition_get: Get the hash code for application definition for SaaS
    - get_appexpress_group_state: Get AppExpress group's state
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


def add_search_application_based_pattern_and(
    appliance: dict,
    pattern: str,
    limit: int = 0,
) -> dict:
    """
    Search application based on pattern and limit
    
    Args:
        appliance: Appliance dict object with session
        pattern: No description
        limit: number of application returned, default is 30
    
    Returns:
        dict: API response
    
    Example:
        >>> add_search_application_based_pattern_and(appliance, pattern="example")
    """
    logger.debug(f"add_search_application_based_pattern_and(appliance={appliance})")
    
    url = RestURL.APPLICATION_NAMES
    
    payload = {
        "pattern": pattern,
        "limit": limit,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_application_groups(
    appliance: dict,
) -> dict:
    """
    Get application groups
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_application_groups(appliance)
    """
    logger.debug(f"get_application_groups(appliance={appliance})")
    
    url = RestURL.APPLICATION_TAGS
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_groups(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application groups
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_groups(appliance)
    """
    logger.debug(f"get_hash_code_application_groups(appliance={appliance})")
    
    url = RestURL.APPLICATION_TAGS_INFO
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_names(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application names
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_names(appliance)
    """
    logger.debug(f"get_hash_code_application_names(appliance={appliance})")
    
    url = RestURL.APPLICATIONS_INFO
    
    return applianceGetBySp(url, appliance)


def get_current_application_definition_compound(
    appliance: dict,
) -> dict:
    """
    Get the current application definition for Compound rules
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_application_definition_compound(appliance)
    """
    logger.debug(f"get_current_application_definition_compound(appliance={appliance})")
    
    url = RestURL.COMPOUND_CLASSIFICATION
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_definition(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application definition for Compound rules
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_definition(appliance)
    """
    logger.debug(f"get_hash_code_application_definition(appliance={appliance})")
    
    url = RestURL.COMPOUND_CLASSIFICATION_INFO
    
    return applianceGetBySp(url, appliance)


def get_current_application_definition_domain(
    appliance: dict,
) -> dict:
    """
    Get the current application definition for Domain Name
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_application_definition_domain(appliance)
    """
    logger.debug(f"get_current_application_definition_domain(appliance={appliance})")
    
    url = RestURL.APP_DEFINITION_DOMAIN_NAME_GET
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_definition_get(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application definition for Domain Name
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_definition_get(appliance)
    """
    logger.debug(f"get_hash_code_application_definition_get(appliance={appliance})")
    
    url = RestURL.DNS_CLASSIFICATION_INFO
    
    return applianceGetBySp(url, appliance)


def get_application_definition_intelligence_portal(
    appliance: dict,
) -> dict:
    """
    Get application definition data for IP Intelligence from portal
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_application_definition_intelligence_portal(appliance)
    """
    logger.debug(f"get_application_definition_intelligence_portal(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_IP_INTELLIGENCE_CLASSIFICATION_DETAIL
    
    return applianceGetBySp(url, appliance)


def get_timestamp_application_definition_intelligence(
    appliance: dict,
) -> dict:
    """
    Get the timestamp for application definition for IP Intelligence
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_timestamp_application_definition_intelligence(appliance)
    """
    logger.debug(f"get_timestamp_application_definition_intelligence(appliance={appliance})")
    
    url = RestURL.INTERNET_DB_IP_INTELLIGENCE_CLASSIFICATION_LAST_UPDATE_TIME
    
    return applianceGetBySp(url, appliance)


def get_current_application_definition_meter(
    appliance: dict,
) -> dict:
    """
    Get the current application definition for Meter Flow
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_application_definition_meter(appliance)
    """
    logger.debug(f"get_current_application_definition_meter(appliance={appliance})")
    
    url = RestURL.METER_FLOW_CLSS
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_definition_get(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application definition for Meter Flow
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_definition_get(appliance)
    """
    logger.debug(f"get_hash_code_application_definition_get(appliance={appliance})")
    
    url = RestURL.METER_FLOW_CLASSIFICATION_INFO
    
    return applianceGetBySp(url, appliance)


def get_current_application_definition_protocol(
    appliance: dict,
) -> dict:
    """
    Get the current application definition for IP Protocol, TCP Port, UDP Port
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_application_definition_protocol(appliance)
    """
    logger.debug(f"get_current_application_definition_protocol(appliance={appliance})")
    
    url = RestURL.APP_DEFINITION_PORT_PROTOCOL_GET
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_definition_get(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application definition for IP Protocol, TCP Port, UDP Port
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_definition_get(appliance)
    """
    logger.debug(f"get_hash_code_application_definition_get(appliance={appliance})")
    
    url = RestURL.PORT_PROTOCOL_CLASSIFICATION_INFO
    
    return applianceGetBySp(url, appliance)


def get_hash_code_application_definition_get(
    appliance: dict,
) -> dict:
    """
    Get the hash code for application definition for SaaS
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_hash_code_application_definition_get(appliance)
    """
    logger.debug(f"get_hash_code_application_definition_get(appliance={appliance})")
    
    url = RestURL.SAAS_CLASSIFICATION_INFO
    
    return applianceGetBySp(url, appliance)


def get_appexpress_group_state(
    appliance: dict,
) -> dict:
    """
    Get AppExpress group's state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appexpress_group_state(appliance)
    """
    logger.debug(f"get_appexpress_group_state(appliance={appliance})")
    
    url = RestURL.APP_EXPRESS_GROUP_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_applicationDefinition(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure applicationDefinition with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_applicationDefinition("<redacted-ip>", config)
    """
    logger.info(f"Configuring applicationDefinition on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_applicationDefinition is a template - customize for your use case")
    return {}

