"""
Template REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: template

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_returns_list_template_groups_applied: Returns the list of template groups applied to the appliance
    - get_returns_history_applied_templates_nepk: Returns history of applied templates by nePk
    - create_new_template_group: Creates a new template group
    - delete_template_group: Deletes a template group
    - get_returns_template_configurations_specified_template: Returns all template configurations or for the specified template group
    - create_new_template_group_existing: Creates a new template group from an existing one or updates the configuration of the requested template group
    - delete_existing_template_group: Deletes existing template group
    - get_returns_order_that_template_groups: Returns the order that template groups will be applied in
    - add_post_order_that_template_groups: Post the order that template groups should be applied in, groups not listed are not in a deterministic order
    - get_returns_selected_templates_template_group: Returns the selected templates in the template group
    - add_selects_provided_templates_request_body: Selects the provided templates in the request body
    - get_returns_association_map_template_groups: Returns the association map of template groups for appliances
    - add_associates_templates_with_specific_appliance: Associates the templates with a specific appliance. The array posted is the complete association for that appliance
    - add_bulk_update_template_associations_multiple: Bulk update template associations for multiple appliances. Updates all appliance-template associations in a single operation
    
    Helper Functions:
    - get_template_by_name: Get template by name
    - template_exists: Check if template exists
    - configure_template: Configure template wrapper
    - delete_all_templates: Delete all templates
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_returns_list_template_groups_applied() -> dict:
    """
    Returns the list of template groups applied to the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_HISTORY_GROUPLIST
    
    return getGmsRestSession(url)


def get_returns_history_applied_templates_nepk() -> dict:
    """
    Returns history of applied templates by nePk
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_HISTORY
    
    return getGmsRestSession(url)


def create_new_template_group(
    name: str,
    templates: List[Dict[str, Any]],
    comment: str = "",
) -> dict:
    """
    Creates a new template group
    
    Args:
        name: No description
        templates: An array of the templates you want to create/update
        comment: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_CREATE
    
    payload = {
        "name": name,
        "templates": templates,
        "comment": comment,
    }
    
    return postGmsRestSession(url, payload)


def delete_template_group(template_group_id: str) -> dict:
    """
    Deletes a template group.
    
    Args:
        template_group_id: Template group ID/primary key
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting template group {template_group_id}")
    url = f"{GmsRestURL.TEMPLATE_TEMPLATEGROUPS}?templateGroupId={template_group_id}"
    
    return deleteGmsRestSession(url)


def get_returns_template_configurations_specified_template(template_group_id: Optional[str] = None) -> dict:
    """
    Returns all template configurations or for the specified template group.
    
    Args:
        template_group_id: Optional template group ID. If provided, gets configurations for specific group.
                           If None, gets all template configurations.
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving template configurations{f' for group {template_group_id}' if template_group_id else ' (all)'}")
    url = GmsRestURL.TEMPLATE_TEMPLATEGROUPS
    if template_group_id:
        url = f"{url}?templateGroupId={template_group_id}"
    
    return getGmsRestSession(url)


def create_new_template_group_existing(
    name: str,
    templates: List[Dict[str, Any]],
    comment: str = "",
) -> dict:
    """
    Creates a new template group from an existing one or updates the configuration of the requested template group 
    
    Args:
        name: No description
        templates: An array of the templates you want to create/update
        comment: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_TEMPLATEGROUPS
    
    payload = {
        "name": name,
        "templates": templates,
        "comment": comment,
    }
    
    return postGmsRestSession(url, payload)


def delete_existing_template_group(
    template_group: str,
    comment: str = "",
) -> dict:
    """
    Deletes existing template group
    
    Args:
        template_group: No description
        comment: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_DELETETEMPLATEGROUP
    
    payload = {
        "templateGroup": template_group,
        "comment": comment,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_order_that_template_groups() -> dict:
    """
    Returns the order that template groups will be applied in
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_TEMPLATEGROUPSPRIORITIES
    
    return getGmsRestSession(url)


def add_post_order_that_template_groups(
    priorities: Optional[List[str]] = None,
) -> dict:
    """
    Post the order that template groups should be applied in, groups not listed are not in a deterministic order
    
    Args:
        priorities: Names of the template groups associated with this appliance
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_TEMPLATEGROUPSPRIORITIES
    
    payload = {
        "priorities": priorities,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_selected_templates_template_group() -> dict:
    """
    Returns the selected templates in the template group
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_TEMPLATE_SELECTION
    
    return getGmsRestSession(url)


def add_selects_provided_templates_request_body(
    data: dict,
) -> dict:
    """
    Selects the provided templates in the request body
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_TEMPLATE_SELECTION
    
    
    return postGmsRestSession(url, data)


def get_returns_association_map_template_groups() -> dict:
    """
    Returns the association map of template groups for appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_APP_ASSOCIATE
    
    return getGmsRestSession(url)


def add_associates_templates_with_specific_appliance(
    template_ids: Optional[List[str]] = None,
) -> dict:
    """
    Associates the templates with a specific appliance. The array posted is the complete association for that appliance.
    
    Args:
        template_ids: Names of the template groups associated with this appliance
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_APP_ASSOCIATE
    
    payload = {
        "templateIds": template_ids,
    }
    
    return postGmsRestSession(url, payload)


def add_bulk_update_template_associations_multiple(
    data: dict,
) -> dict:
    """
    Bulk update template associations for multiple appliances. Updates all appliance-template associations in a single operation.
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TEMPLATE_APPLIANCEASSOCIATION2
    
    
    return postGmsRestSession(url, data)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def get_template_by_name(name: str, gms: object) -> Optional[Dict[str, Any]]:
    """
    Get Template by name.
    
    Args:
        name: Name of the template
        gms: GMS session object
    
    Returns:
        dict: Template data if found, None otherwise
    
    Example:
        >>> resource = get_template_by_name("MyResource", gms)
    """
    logger.debug(f"Looking up template by name: {name}")
    
    # Get all resources and search by name
    all_resources = get_returns_template_configurations_specified_template()
    
    # Search logic depends on response structure
    if isinstance(all_resources, list):
        for item in all_resources:
            if isinstance(item, dict) and item.get("name") == name:
                logger.debug(f"Found template '{name}' with ID: {item.get('id')}")
                return item
    elif isinstance(all_resources, dict):
        for key, item in all_resources.items():
            if isinstance(item, dict) and item.get("name") == name:
                logger.debug(f"Found template '{name}' with key: {key}")
                return item
    
    logger.debug(f"Template '{name}' not found")
    return None


def template_exists(name: str, gms: object) -> bool:
    """
    Check if template exists by name.
    
    Args:
        name: Name to check
        gms: GMS session object
    
    Returns:
        bool: True if exists, False otherwise
    
    Example:
        >>> if template_exists("MyResource", gms):
        ...     print("Found it!")
    """
    result = get_template_by_name(name, gms) if "get_template_by_name" in dir() else None
    exists = result is not None
    logger.debug(f"Template '{name}' exists: {exists}")
    return exists


def configure_template(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure template with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_template(config, gms)
    """
    logger.info(f"Configuring template: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_template is a template - customize for your use case")
    return {}


def delete_all_templates(gms: object) -> List[dict]:
    """
    Delete all templates.
    
    Args:
        gms: GMS session object
    
    Returns:
        list: List of deletion results
    
    Example:
        >>> results = delete_all_templates(gms)
        >>> print(f"Deleted {len(results)} items")
    """
    logger.info(f"Deleting all templates")
    
    # Get all resources
    all_resources = get_returns_template_configurations_specified_template()
    
    results = []
    if isinstance(all_resources, list):
        for item in all_resources:
            try:
                # Delete logic - customize based on endpoint structure
                logger.warning("delete_all_templates needs customization")
                # result = delete_template(item.get("id"), gms)
                # results.append(result)
            except Exception as e:
                logger.error(f"Failed to delete: {e}")
    
    logger.debug(f"Deleted {len(results)} template(s)")
    return results
