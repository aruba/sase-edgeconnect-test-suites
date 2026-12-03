"""
User Defined Applications REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: userDefinedApplications

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_dependencies_specific_user_application: Get all dependencies of a specific user application
    - get_dependencies_specific_user_group: Get all dependencies of a specific user group
    - delete_user_defined_applications: delete all user defined applications
    - get_user_defined_applications: Get all the user defined applications
    - add_user_defined_app: add/updates the user defined app(s)
    - delete_user_application_priority: Delete user application by priority
    - get_user_defined_application_matching: Get user defined application matching a priority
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


def get_dependencies_specific_user_application(
    appliance: dict,
    name: str,
) -> dict:
    """
    Get all dependencies of a specific user application
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dependencies_specific_user_application(appliance, name="value")
    """
    logger.debug(f"get_dependencies_specific_user_application(appliance={appliance}, name={name})")
    
    url = RestURL.DEPENDENCY_USER_APP_NAME % (name)
    
    return applianceGetBySp(url, appliance)


def get_dependencies_specific_user_group(
    appliance: dict,
    name: str,
) -> dict:
    """
    Get all dependencies of a specific user group
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dependencies_specific_user_group(appliance, name="value")
    """
    logger.debug(f"get_dependencies_specific_user_group(appliance={appliance}, name={name})")
    
    url = RestURL.DEPENDENCY_USER_GROUPS_NAME % (name)
    
    return applianceGetBySp(url, appliance)


def delete_user_defined_applications(
    appliance: dict,
) -> dict:
    """
    delete all user defined applications
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_user_defined_applications(appliance)
    """
    logger.debug(f"delete_user_defined_applications(appliance={appliance})")
    
    url = RestURL.USER_APPS
    
    return applianceRestDeleteBySp(url, appliance)


def get_user_defined_applications(
    appliance: dict,
) -> dict:
    """
    Get all the user defined applications
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_user_defined_applications(appliance)
    """
    logger.debug(f"get_user_defined_applications(appliance={appliance})")
    
    url = RestURL.USER_APPS
    
    return applianceGetBySp(url, appliance)


def add_user_defined_app(
    appliance: dict,
    data: Dict[str, Any],
    options: Dict[str, Any],
) -> dict:
    """
    add/updates the user defined app(s)
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_user_defined_app(appliance, data={...}, options={...})
    """
    logger.debug(f"add_user_defined_app(appliance={appliance})")
    
    url = RestURL.USER_APPS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_user_application_priority(
    appliance: dict,
    priority: str,
) -> dict:
    """
    Delete user application by priority
    
    Args:
        appliance: Appliance dict object with session
        priority: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_user_application_priority(appliance, priority="value")
    """
    logger.debug(f"delete_user_application_priority(appliance={appliance}, priority={priority})")
    
    url = RestURL.USER_APPS_PRIORITY % (priority)
    
    return applianceRestDeleteBySp(url, appliance)


def get_user_defined_application_matching(
    appliance: dict,
    priority: str,
) -> dict:
    """
    Get user defined application matching a priority
    
    Args:
        appliance: Appliance dict object with session
        priority: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_user_defined_application_matching(appliance, priority="value")
    """
    logger.debug(f"get_user_defined_application_matching(appliance={appliance}, priority={priority})")
    
    url = RestURL.USER_APPS_PRIORITY % (priority)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_userDefinedApplication(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure userDefinedApplication with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_userDefinedApplication("<redacted-ip>", config)
    """
    logger.info(f"Configuring userDefinedApplication on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_userDefinedApplication is a template - customize for your use case")
    return {}

