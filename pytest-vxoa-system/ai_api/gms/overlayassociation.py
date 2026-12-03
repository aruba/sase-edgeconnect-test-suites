"""
REST API functions for overlayassociation

This module provides functions to interact with the Overlayassociation REST API endpoints.

Auto-generated from OpenAPI specification
"""

from typing import Optional, Dict, Any, Union, List
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)
from api.common.http_exceptions import EnhancedHTTPException
import logging
import time

logger = logging.getLogger(__name__)


# ============================================================================
# Basic API Functions
# ============================================================================


def get_all_associations():
    """
    Get all overlay associations
    
    Returns a dictionary where keys are overlay IDs and values are lists of appliance IDs (nePk).
    
    Endpoint: GET /gms/overlays/association
    
    Returns:
        dict: Dictionary mapping overlay IDs to lists of appliance IDs
        Example: {"1": ["0.NE", "1.NE"], "2": ["0.NE"]}
    """
    url = GmsRestURL.GMS_OVERLAYS_ASSOCIATION
    response = getGmsRestSession(url)
    return response


def get_appliances_in_overlay(overlay_id):
    """
    Get list of appliances in a specific overlay
    
    Endpoint: GET /gms/overlays/association?overlayId={overlay_id}
    
    Parameters:
        overlay_id (str or int): Overlay ID
    
    Returns:
        list: List of appliance IDs (nePk) in the overlay
        
    Example:
        >>> appliances = get_appliances_in_overlay(1)
        >>> print(appliances)  # ["0.NE", "1.NE", "2.NE"]
    """
    url = f"{GmsRestURL.GMS_OVERLAYS_ASSOCIATION}?overlayId={overlay_id}"
    response = getGmsRestSession(url)
    
    # Response format: {"overlay_id": ["nepk1", "nepk2", ...]}
    overlay_id_str = str(overlay_id)
    if isinstance(response, dict) and overlay_id_str in response:
        return response[overlay_id_str]
    return []


def add_associations(association_data):
    """
    Add appliances to overlays
    
    Low-level function that directly posts association data.
    For higher-level operations, use apply_overlay_to_appliances() or apply_overlays_to_all_appliances().
    
    Endpoint: POST /gms/overlays/association
    
    Parameters:
        association_data (list): List of association dicts
            Format: [{"nePk": "0.NE", "overlayId": "1"}, {"nePk": "1.NE", "overlayId": "1"}, ...]
    
    Returns:
        Response data and status code
        
    Example:
        >>> associations = [
        >>>     {"nePk": "0.NE", "overlayId": "1"},
        >>>     {"nePk": "1.NE", "overlayId": "1"}
        >>> ]
        >>> add_associations(associations)
    """
    url = GmsRestURL.GMS_OVERLAYS_ASSOCIATION
    response = postGmsRestSession(url, association_data)
    return response


def remove_associations(association_data):
    """
    Remove appliances from overlays using bulk remove endpoint
    
    Endpoint: POST /gms/overlays/association/remove
    
    Parameters:
        association_data (list): List of association dicts to remove
            Format: [{"nePk": "0.NE", "overlayId": "1"}, {"nePk": "1.NE", "overlayId": "1"}, ...]
    
    Returns:
        Response data and status code
        
    Example:
        >>> associations = [
        >>>     {"nePk": "0.NE", "overlayId": "1"},
        >>>     {"nePk": "1.NE", "overlayId": "1"}
        >>> ]
        >>> remove_associations(associations)
    """
    url = GmsRestURL.GMS_OVERLAYS_REMOVE
    response = postGmsRestSession(url, association_data)
    return response


def delete_appliance_from_overlay(overlay_id, ne_pk):
    """
    Remove a single appliance from a single overlay
    
    Endpoint: DELETE /gms/overlays/association?overlayId={overlay_id}&nePk={ne_pk}
    
    Parameters:
        overlay_id (str or int): Overlay ID
        ne_pk (str): Appliance network element primary key (e.g., "0.NE")
    
    Returns:
        Response data and status code
        
    Example:
        >>> delete_appliance_from_overlay(overlay_id=1, ne_pk="0.NE")
    """
    url = f"{GmsRestURL.GMS_OVERLAYS_ASSOCIATION}?overlayId={overlay_id}&nePk={ne_pk}"
    response = deleteGmsRestSession(url)
    return response


# ============================================================================
# Helper Functions - Based on existing patterns from gmsrestsession.py
# ============================================================================


def apply_overlay_to_appliances(overlay_id, appliance_ids=None):
    """
    Apply a single overlay to one or more appliances
    
    If appliance_ids is None, applies to all appliances in the system.
    
    Parameters:
        overlay_id (str or int): Overlay ID to apply
        appliance_ids (list or str, optional): Single appliance ID or list of appliance IDs.
                                               If None, applies to all appliances.
    
    Returns:
        Response data and status code
        
    Examples:
        >>> # Apply to specific appliances
        >>> apply_overlay_to_appliances(overlay_id=1, appliance_ids=["0.NE", "1.NE"])
        
        >>> # Apply to single appliance
        >>> apply_overlay_to_appliances(overlay_id=1, appliance_ids="0.NE")
        
        >>> # Apply to all appliances
        >>> apply_overlay_to_appliances(overlay_id=1)
    """
    # Get appliance IDs if not provided
    if appliance_ids is None:
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        appliance_ids = [app['nePk'] for app in appliances]
        logger.info(f"Applying overlay {overlay_id} to all {len(appliance_ids)} appliances")
    else:
        # Convert single appliance to list
        if isinstance(appliance_ids, str):
            appliance_ids = [appliance_ids]
    
    # Build association data
    overlay_id_str = str(overlay_id)
    association_data = [
        {"nePk": ne_pk, "overlayId": overlay_id_str}
        for ne_pk in appliance_ids
    ]
    
    # Apply associations
    response = add_associations(association_data)
    logger.info(f"Applied overlay {overlay_id} to {len(appliance_ids)} appliances")
    
    return response


def apply_overlays_to_appliance(appliance_id, overlay_ids):
    """
    Apply multiple overlays to a single appliance
    
    Parameters:
        appliance_id (str): Appliance network element primary key (e.g., "0.NE")
        overlay_ids (list): List of overlay IDs to apply
    
    Returns:
        Response data and status code
        
    Example:
        >>> apply_overlays_to_appliance(appliance_id="0.NE", overlay_ids=[1, 2, 3])
    """
    if isinstance(overlay_ids, (str, int)):
        overlay_ids = [overlay_ids]
    
    # Build association data
    association_data = [
        {"nePk": appliance_id, "overlayId": str(overlay_id)}
        for overlay_id in overlay_ids
    ]
    
    response = add_associations(association_data)
    logger.info(f"Applied {len(overlay_ids)} overlays to appliance {appliance_id}")
    
    return response


def apply_overlays_to_all_appliances(overlay_ids=None):
    """
    Apply one or more overlays to all appliances in the system
    
    Parameters:
        overlay_ids (list or str or int, optional): Overlay ID(s) to apply.
                                                    If None, applies all overlays to all appliances.
    
    Returns:
        Response data and status code
        
    Examples:
        >>> # Apply specific overlays to all appliances
        >>> apply_overlays_to_all_appliances(overlay_ids=[1, 2])
        
        >>> # Apply all overlays to all appliances
        >>> apply_overlays_to_all_appliances()
    """
    # Get all appliances
    appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
    appliance_ids = [app['nePk'] for app in appliances]
    
    # Get overlay IDs if not provided
    if overlay_ids is None:
        from ai_api.gms import overlays as overlays_module
        overlays = overlays_module.get_all_overlays()
        overlay_ids = [overlay['id'] for overlay in overlays]
        logger.info(f"Applying all {len(overlay_ids)} overlays to all {len(appliance_ids)} appliances")
    else:
        # Convert single overlay to list
        if isinstance(overlay_ids, (str, int)):
            overlay_ids = [overlay_ids]
    
    # Build association data - apply each overlay to each appliance
    association_data = [
        {"nePk": ne_pk, "overlayId": str(overlay_id)}
        for ne_pk in appliance_ids
        for overlay_id in overlay_ids
    ]
    
    response = add_associations(association_data)
    logger.info(f"Applied {len(overlay_ids)} overlays to {len(appliance_ids)} appliances "
               f"({len(association_data)} total associations)")
    
    return response


def remove_overlay_from_appliances(overlay_id, appliance_ids=None, use_bulk_remove=True):
    """
    Remove a single overlay from one or more appliances
    
    Parameters:
        overlay_id (str or int): Overlay ID to remove
        appliance_ids (list or str, optional): Appliance ID(s) to remove overlay from.
                                               If None, removes from all appliances.
        use_bulk_remove (bool, optional): Use bulk remove endpoint (POST to /remove) vs individual DELETE calls.
                                         Default: True (more efficient)
    
    Returns:
        Response data or count of removed associations
        
    Examples:
        >>> # Remove from specific appliances
        >>> remove_overlay_from_appliances(overlay_id=1, appliance_ids=["0.NE", "1.NE"])
        
        >>> # Remove from all appliances
        >>> remove_overlay_from_appliances(overlay_id=1)
    """
    overlay_id_str = str(overlay_id)
    
    # Get appliance IDs if not provided
    if appliance_ids is None:
        current_associations = get_all_associations()
        if overlay_id_str in current_associations:
            appliance_ids = current_associations[overlay_id_str]
        else:
            logger.info(f"Overlay {overlay_id} has no associations")
            return None
    else:
        # Convert single appliance to list
        if isinstance(appliance_ids, str):
            appliance_ids = [appliance_ids]
    
    if use_bulk_remove:
        # Use bulk remove endpoint
        association_data = [
            {"nePk": ne_pk, "overlayId": overlay_id_str}
            for ne_pk in appliance_ids
        ]
        response = remove_associations(association_data)
        logger.info(f"Removed overlay {overlay_id} from {len(appliance_ids)} appliances using bulk remove")
    else:
        # Use individual DELETE calls
        for ne_pk in appliance_ids:
            delete_appliance_from_overlay(overlay_id=overlay_id_str, ne_pk=ne_pk)
            time.sleep(1)  # Small delay between deletions
        logger.info(f"Removed overlay {overlay_id} from {len(appliance_ids)} appliances using individual DELETEs")
        response = len(appliance_ids)
    
    return response


def remove_overlays_from_appliance(appliance_id, overlay_ids=None, use_bulk_remove=True):
    """
    Remove one or more overlays from a single appliance
    
    Parameters:
        appliance_id (str): Appliance network element primary key
        overlay_ids (list or str or int, optional): Overlay ID(s) to remove.
                                                    If None, removes all overlays from appliance.
        use_bulk_remove (bool, optional): Use bulk remove endpoint. Default: True
    
    Returns:
        Response data or count of removed associations
        
    Examples:
        >>> # Remove specific overlays
        >>> remove_overlays_from_appliance(appliance_id="0.NE", overlay_ids=[1, 2])
        
        >>> # Remove all overlays
        >>> remove_overlays_from_appliance(appliance_id="0.NE")
    """
    # Get overlay IDs if not provided
    if overlay_ids is None:
        current_associations = get_all_associations()
        overlay_ids = [
            overlay_id for overlay_id, appliances in current_associations.items()
            if appliance_id in appliances
        ]
        logger.info(f"Removing all {len(overlay_ids)} overlays from appliance {appliance_id}")
    else:
        # Convert single overlay to list
        if isinstance(overlay_ids, (str, int)):
            overlay_ids = [overlay_ids]
    
    if use_bulk_remove:
        # Use bulk remove endpoint
        association_data = [
            {"nePk": appliance_id, "overlayId": str(overlay_id)}
            for overlay_id in overlay_ids
        ]
        response = remove_associations(association_data)
        logger.info(f"Removed {len(overlay_ids)} overlays from appliance {appliance_id} using bulk remove")
    else:
        # Use individual DELETE calls
        for overlay_id in overlay_ids:
            delete_appliance_from_overlay(overlay_id=str(overlay_id), ne_pk=appliance_id)
            time.sleep(1)
        logger.info(f"Removed {len(overlay_ids)} overlays from appliance {appliance_id} using individual DELETEs")
        response = len(overlay_ids)
    
    return response


def remove_all_associations(use_bulk_remove=True):
    """
    Remove all overlay associations from all appliances
    
    Parameters:
        use_bulk_remove (bool, optional): Use bulk remove endpoint. Default: True
    
    Returns:
        int: Count of associations removed
        
    Example:
        >>> count = remove_all_associations()
        >>> print(f"Removed {count} associations")
    """
    current_associations = get_all_associations()
    
    if not current_associations:
        logger.info("No overlay associations to remove")
        return 0
    
    total_removed = 0
    
    if use_bulk_remove:
        # Build list of all associations to remove
        association_data = []
        for overlay_id, appliance_ids in current_associations.items():
            for ne_pk in appliance_ids:
                association_data.append({"nePk": ne_pk, "overlayId": overlay_id})
        
        if association_data:
            remove_associations(association_data)
            total_removed = len(association_data)
            logger.info(f"Removed all {total_removed} overlay associations using bulk remove")
    else:
        # Use individual DELETE calls
        for overlay_id, appliance_ids in current_associations.items():
            for ne_pk in appliance_ids:
                delete_appliance_from_overlay(overlay_id=overlay_id, ne_pk=ne_pk)
                total_removed += 1
                time.sleep(1)
        logger.info(f"Removed all {total_removed} overlay associations using individual DELETEs")
    
    return total_removed


def get_overlays_for_appliance(appliance_id):
    """
    Get list of overlay IDs that are applied to a specific appliance
    
    Parameters:
        appliance_id (str): Appliance network element primary key
    
    Returns:
        list: List of overlay IDs applied to the appliance
        
    Example:
        >>> overlays = get_overlays_for_appliance("0.NE")
        >>> print(overlays)  # ["1", "2", "3"]
    """
    current_associations = get_all_associations()
    
    overlay_ids = [
        overlay_id for overlay_id, appliances in current_associations.items()
        if appliance_id in appliances
    ]
    
    return overlay_ids


def verify_overlay_association(overlay_id, appliance_id):
    """
    Check if a specific overlay is associated with a specific appliance
    
    Parameters:
        overlay_id (str or int): Overlay ID
        appliance_id (str): Appliance network element primary key
    
    Returns:
        bool: True if associated, False otherwise
        
    Example:
        >>> if verify_overlay_association(overlay_id=1, appliance_id="0.NE"):
        >>>     print("Association exists")
    """
    overlay_id_str = str(overlay_id)
    current_associations = get_all_associations()
    
    if overlay_id_str in current_associations:
        return appliance_id in current_associations[overlay_id_str]
    
    return False


def get_association_count():
    """
    Get total count of overlay associations in the system
    
    Returns:
        int: Total number of overlay-appliance associations
        
    Example:
        >>> count = get_association_count()
        >>> print(f"Total associations: {count}")
    """
    current_associations = get_all_associations()
    
    total = sum(len(appliances) for appliances in current_associations.values())
    
    return total
