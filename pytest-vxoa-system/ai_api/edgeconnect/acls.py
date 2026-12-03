"""
Acls REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: acls

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_access_lists: Get the current Access lists settings.
    - modify_current_access_lists: Modify the current Access lists settings.
    - delete_access_list_aclname: Delete Access list {aclName}.
    - get_setting_access_list_aclname: Get the setting of Access list {aclName}.
    - get_dependency_acl: Get dependency information for ACL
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


def get_current_access_lists(
    appliance: dict,
) -> dict:
    """
    Get the current Access lists settings.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_access_lists(appliance)
    """
    logger.debug(f"get_current_access_lists(appliance={appliance})")
    
    url = RestURL.ACLS
    
    return applianceGetBySp(url, appliance)


def modify_current_access_lists(
    appliance: dict,
    data: Optional[Dict[str, Any]] = None,
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify the current Access lists settings.
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_access_lists(appliance)
    """
    logger.debug(f"modify_current_access_lists(appliance={appliance})")
    
    url = RestURL.ACLS
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_access_list_aclname(
    appliance: dict,
    acl_name: str,
) -> dict:
    """
    Delete Access list {aclName}.
    
    Args:
        appliance: Appliance dict object with session
        acl_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_access_list_aclname(appliance, acl_name="value")
    """
    logger.debug(f"delete_access_list_aclname(appliance={appliance}, acl_name={acl_name})")
    
    url = RestURL.ACLS_ACLNAME % (acl_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_setting_access_list_aclname(
    appliance: dict,
    acl_name: str,
) -> dict:
    """
    Get the setting of Access list {aclName}.
    
    Args:
        appliance: Appliance dict object with session
        acl_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_setting_access_list_aclname(appliance, acl_name="value")
    """
    logger.debug(f"get_setting_access_list_aclname(appliance={appliance}, acl_name={acl_name})")
    
    url = RestURL.ACLS_ACLNAME % (acl_name)
    
    return applianceGetBySp(url, appliance)


def get_dependency_acl(
    appliance: dict,
    acl_name: str,
) -> dict:
    """
    Get dependency information for ACL
    
    Args:
        appliance: Appliance dict object with session
        acl_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_dependency_acl(appliance, acl_name="value")
    """
    logger.debug(f"get_dependency_acl(appliance={appliance}, acl_name={acl_name})")
    
    url = RestURL.DEPENDENCY_ACL_ACL_NAME % (acl_name)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_acl(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure acl with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_acl("<redacted-ip>", config)
    """
    logger.info(f"Configuring acl on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_acl is a template - customize for your use case")
    return {}
