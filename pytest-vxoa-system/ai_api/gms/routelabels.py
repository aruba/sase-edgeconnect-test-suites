"""
REST API functions for routelabels

This module provides functions to interact with the Routelabels REST API endpoints.

Auto-generated from OpenAPI specification
"""

from typing import Optional, Dict, Any, Union
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)
from api.common.http_exceptions import EnhancedHTTPException
import logging

logger = logging.getLogger(__name__)


def get_all_route_labels():
    """
    Get all route labels

    Endpoint: GET /routeLabels

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ROUTE_LABELS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_route_labels(id=None, name=None, comment=None, version=None, ipSlaCondition=None):
    """
    Add route labels

    Endpoint: POST /routeLabels

    Parameters:
        id (integer, optional)
        name (string, optional)
        comment (string, optional)
        version (integer, optional)
        ipSlaCondition (integer, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ROUTE_LABELS
    data = {}
    if id is not None:
        data["id"] = id
    if name is not None:
        data["name"] = name
    if comment is not None:
        data["comment"] = comment
    if version is not None:
        data["version"] = version
    if ipSlaCondition is not None:
        data["ipSlaCondition"] = ipSlaCondition

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_next_label():
    """
    Get next label id

    Endpoint: GET /routeLabels/nextId

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ROUTE_LABELS_NEXTID
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_next_version():
    """
    Get next version counter for the route label

    Endpoint: GET /routeLabels/versionCounter

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ROUTE_LABELS_VERSIONCOUNTER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_route_label_status(ne_pk):
    """
    Get route label status for a specific appliance
    
    Endpoint: GET /routeLabels/state?nePk={ne_pk}
    
    Parameters:
        ne_pk (str): Network element primary key (appliance ID)
    
    Returns:
        dict: Route label status information including status and duration for each label
        
    Example:
        >>> status = get_route_label_status("12345")
        >>> # Returns: {"1": {"name": "Internet", "status": "UP", "duration": 3600}, ...}
    """
    url = GmsRestURL.ROUTE_LABELS_STATUS % ne_pk
    response = getGmsRestSession(url)
    return response


# ============================================================================
# Helper Functions - Based on existing patterns from test templates
# ============================================================================


def create_route_label(name, comment="", ipsla_condition=False):
    """
    Create a new route label with automatic ID and version assignment
    
    This is a high-level function that automatically:
    - Gets the next available label ID
    - Gets the next version counter
    - Creates the label with proper structure
    - Posts the updated configuration
    
    Parameters:
        name (str): Name of the route label
        comment (str, optional): Description/comment for the label
        ipsla_condition (bool, optional): Enable IP SLA condition monitoring. Default: False
    
    Returns:
        dict: Created route label information including assigned ID
        
    Example:
        >>> label = create_route_label("TestLabel", comment="Test route label", ipsla_condition=True)
        >>> print(label['id'])  # Prints the assigned ID
    """
    # Get current route labels
    route_labels = get_all_route_labels()
    
    # Get next available ID and version
    next_id_response = get_next_label()
    next_id = str(next_id_response['nextId'])
    
    version_response = get_next_version()
    version_id = int(version_response['nextId'])
    
    # Create new label structure
    new_label = {
        next_id: {
            "id": int(next_id),
            "name": name,
            "comment": comment,
            "version": version_id,
            "ipSlaCondition": ipsla_condition
        }
    }
    
    # Update route labels with new label
    route_labels.update(new_label)
    
    # Post updated configuration
    postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_labels)
    
    logger.info(f"Created route label '{name}' with ID {next_id}")
    return new_label[next_id]


def create_route_labels_batch(label_names, comment="", ipsla_condition=False):
    """
    Create multiple route labels in a single operation (more efficient than creating one by one)
    
    Parameters:
        label_names (list): List of label names to create
        comment (str, optional): Description/comment for all labels
        ipsla_condition (bool, optional): Enable IP SLA condition monitoring. Default: False
    
    Returns:
        dict: Dictionary mapping label IDs to label information
        
    Example:
        >>> labels = create_route_labels_batch(["Label1", "Label2", "Label3"])
        >>> print(list(labels.keys()))  # Prints the assigned IDs
    """
    if isinstance(label_names, str):
        label_names = [label_names]
    
    # Get current route labels
    route_labels = get_all_route_labels()
    
    # Get next available ID and version
    next_id_response = get_next_label()
    next_id = int(next_id_response['nextId'])
    
    version_response = get_next_version()
    version_id = int(version_response['nextId'])
    
    # Create batch of new labels
    new_labels = {}
    for label_name in label_names:
        new_labels[str(next_id)] = {
            "id": next_id,
            "name": label_name,
            "comment": comment,
            "version": version_id,
            "ipSlaCondition": ipsla_condition
        }
        next_id += 1
        version_id += 1
    
    # Update route labels with new labels
    route_labels.update(new_labels)
    
    # Post updated configuration
    postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_labels)
    
    logger.info(f"Created {len(label_names)} route labels in batch")
    return new_labels


def get_route_label_by_name(label_name):
    """
    Get a route label by its name
    
    Parameters:
        label_name (str): Name of the route label to find
    
    Returns:
        dict or None: Route label information if found, None otherwise
        
    Example:
        >>> label = get_route_label_by_name("Internet")
        >>> if label:
        >>>     print(f"Found label with ID {label['id']}")
    """
    route_labels = get_all_route_labels()
    
    for label_id, label_data in route_labels.items():
        if label_data.get('name') == label_name:
            # Include the ID in the returned data
            label_data['label_id'] = label_id
            return label_data
    
    return None


def get_route_label_by_id(label_id):
    """
    Get a route label by its ID
    
    Parameters:
        label_id (str or int): ID of the route label to find
    
    Returns:
        dict or None: Route label information if found, None otherwise
        
    Example:
        >>> label = get_route_label_by_id(5)
        >>> if label:
        >>>     print(f"Label name: {label['name']}")
    """
    route_labels = get_all_route_labels()
    label_id = str(label_id)
    
    if label_id in route_labels:
        label_data = route_labels[label_id]
        label_data['label_id'] = label_id
        return label_data
    
    return None


def get_route_label_id_by_name(label_name):
    """
    Get the ID of a route label by its name
    
    Parameters:
        label_name (str): Name of the route label
    
    Returns:
        str or None: Label ID if found, None otherwise
        
    Example:
        >>> label_id = get_route_label_id_by_name("Internet")
        >>> if label_id:
        >>>     print(f"Label ID is {label_id}")
    """
    label = get_route_label_by_name(label_name)
    return label.get('label_id') if label else None


def route_label_exists(label_name):
    """
    Check if a route label exists by name
    
    Parameters:
        label_name (str): Name of the route label to check
    
    Returns:
        bool: True if label exists, False otherwise
        
    Example:
        >>> if route_label_exists("TestLabel"):
        >>>     print("Label exists")
    """
    return get_route_label_by_name(label_name) is not None


def delete_route_label(label_id):
    """
    Delete a route label by its ID
    
    Parameters:
        label_id (str or int): ID of the route label to delete
    
    Returns:
        bool: True if deleted successfully, False if label not found
        
    Example:
        >>> deleted = delete_route_label(5)
        >>> if deleted:
        >>>     print("Label deleted successfully")
    """
    route_labels = get_all_route_labels()
    label_id = str(label_id)
    
    if label_id in route_labels:
        del route_labels[label_id]
        postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_labels)
        logger.info(f"Deleted route label with ID {label_id}")
        return True
    
    logger.warning(f"Route label with ID {label_id} not found")
    return False


def delete_route_label_by_name(label_name):
    """
    Delete a route label by its name
    
    Parameters:
        label_name (str): Name of the route label to delete
    
    Returns:
        bool: True if deleted successfully, False if label not found
        
    Example:
        >>> deleted = delete_route_label_by_name("TestLabel")
        >>> if deleted:
        >>>     print("Label deleted successfully")
    """
    label_id = get_route_label_id_by_name(label_name)
    
    if label_id:
        return delete_route_label(label_id)
    
    logger.warning(f"Route label '{label_name}' not found")
    return False


def delete_all_route_labels(exclude_ids=None, keep_id_1=True):
    """
    Delete all route labels except specified ones
    
    By default, keeps label ID 1 (Internet) which is typically a system label.
    
    Parameters:
        exclude_ids (list, optional): List of label IDs to keep. Default: None
        keep_id_1 (bool, optional): Always keep label ID 1 (Internet). Default: True
    
    Returns:
        int: Number of labels deleted
        
    Example:
        >>> deleted_count = delete_all_route_labels(exclude_ids=[2, 3])
        >>> print(f"Deleted {deleted_count} labels")
        
        >>> # Delete all except ID 1
        >>> deleted_count = delete_all_route_labels()
    """
    route_labels = get_all_route_labels()
    
    if exclude_ids is None:
        exclude_ids = []
    
    # Convert to strings for comparison
    exclude_ids = [str(lid) for lid in exclude_ids]
    
    if keep_id_1 and '1' not in exclude_ids:
        exclude_ids.append('1')
    
    # Create filtered dictionary with only labels to keep
    original_count = len(route_labels)
    filtered_labels = {
        label_id: label_data 
        for label_id, label_data in route_labels.items() 
        if label_id in exclude_ids
    }
    
    deleted_count = original_count - len(filtered_labels)
    
    if deleted_count > 0:
        postGmsRestSession(GmsRestURL.ROUTE_LABELS, filtered_labels)
        logger.info(f"Deleted {deleted_count} route labels")
    
    return deleted_count


def update_route_label(label_id=None, label_name=None, new_name=None, 
                       comment=None, ipsla_condition=None):
    """
    Update properties of an existing route label
    
    Can update by label ID or label name. If both provided, label_id takes precedence.
    
    Parameters:
        label_id (str or int, optional): ID of the label to update
        label_name (str, optional): Name of the label to update (used if label_id not provided)
        new_name (str, optional): New name for the label
        comment (str, optional): New comment for the label
        ipsla_condition (bool, optional): New IP SLA condition setting
    
    Returns:
        bool: True if updated successfully, False if label not found
        
    Raises:
        Exception: If update fails (rolled back automatically)
        
    Example:
        >>> # Update by ID
        >>> update_route_label(label_id=5, new_name="UpdatedLabel", ipsla_condition=True)
        
        >>> # Update by name
        >>> update_route_label(label_name="OldName", new_name="NewName", comment="Updated comment")
    """
    route_labels = get_all_route_labels()
    
    # Find the label to update
    target_id = None
    if label_id is not None:
        target_id = str(label_id)
        if target_id not in route_labels:
            logger.warning(f"Route label with ID {label_id} not found")
            return False
    elif label_name is not None:
        target_id = get_route_label_id_by_name(label_name)
        if not target_id:
            logger.warning(f"Route label '{label_name}' not found")
            return False
    else:
        raise ValueError("Either label_id or label_name must be provided")
    
    # Backup original data for rollback
    original_data = route_labels[target_id].copy()
    
    # Check for name conflicts if renaming
    if new_name and new_name != original_data.get('name'):
        for lid, ldata in route_labels.items():
            if ldata.get('name') == new_name and lid != target_id:
                raise ValueError(f"Route label name '{new_name}' already exists with ID {lid}")
    
    # Apply updates
    updated_data = route_labels[target_id]
    if new_name is not None:
        updated_data['name'] = new_name
    if comment is not None:
        updated_data['comment'] = comment
    if ipsla_condition is not None:
        updated_data['ipSlaCondition'] = ipsla_condition
    
    # Try to post update
    try:
        postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_labels)
        logger.info(f"Updated route label {target_id}")
        return True
    except Exception as e:
        # Rollback on failure
        logger.error(f"Update failed: {e}. Rolling back.")
        route_labels[target_id] = original_data
        postGmsRestSession(GmsRestURL.ROUTE_LABELS, route_labels)
        raise


def verify_route_labels(label_names):
    """
    Verify that all specified route labels exist
    
    Parameters:
        label_names (list or str): Label name or list of label names to verify
    
    Returns:
        tuple: (all_exist: bool, missing_labels: list)
        
    Example:
        >>> all_exist, missing = verify_route_labels(["Label1", "Label2", "Label3"])
        >>> if not all_exist:
        >>>     print(f"Missing labels: {missing}")
    """
    if isinstance(label_names, str):
        label_names = [label_names]
    
    route_labels = get_all_route_labels()
    existing_names = {label_data['name'] for label_data in route_labels.values()}
    
    missing_labels = [name for name in label_names if name not in existing_names]
    
    all_exist = len(missing_labels) == 0
    
    if all_exist:
        logger.info(f"All {len(label_names)} route labels verified successfully")
    else:
        logger.warning(f"Missing route labels: {missing_labels}")
    
    return all_exist, missing_labels

