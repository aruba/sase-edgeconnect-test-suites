"""
REST API functions for interfacelabels

This module provides functions to interact with the Interfacelabels REST API endpoints.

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


def get_all_labels_type(type=None, active=None):
    """
    Returns all the labels for the given type

    Endpoint: GET /gms/interfaceLabels

    Parameters:
        type (string, optional): The type of interface that you want to retrieve the list of labels of [wan, lan].
        active (boolean, optional): Boolean flag to return only the active (active = true) or only inactive (acive = false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_INTERFACELABELS
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if active is not None:
        query_params.append(f"active={active}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_save_interface(deleteDependencies=None, lan=None, wan=None):
    """
    Save interface labels, will completely replace the current implementation.

    Endpoint: POST /gms/interfaceLabels

    Parameters:
        deleteDependencies (boolean, optional): Whether or not you want to delete the labels from port profiles and templates using it
        lan (object, optional): A map of lan labels. The key of the label is the label id  
        wan (object, optional): A map of wan labels. The key of the label is the label id  

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_INTERFACELABELS
    query_params = []
    if deleteDependencies is not None:
        query_params.append(f"deleteDependencies={deleteDependencies}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if lan is not None:
        data["lan"] = lan
    if wan is not None:
        data["wan"] = wan

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_pushes_active(nePk):
    """
    Pushes the active interface labels on Orchestrator to appliance

    Endpoint: POST /interfaceLabels

    Parameters:
        nePk (string, required): The nePk of the appliance you wish to apply the labels to

    Returns:
        Response data and status code
    """
    url = GmsRestURL.INTERFACELABELS_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response


# ============================================================================
# HELPER FUNCTIONS - Based on actual usage patterns in AI_VXOA_SYSTEM
# ============================================================================

import time

def get_all_labels(active_only=True):
    """
    Get all interface labels (WAN and LAN)
    
    Endpoint: GET /gms/interfaceLabels
    
    Parameters:
        active_only (bool, optional): If True, only return active labels (default: True)
    
    Returns:
        dict: Labels dictionary with 'wan' and 'lan' keys
              Example: {"wan": {"1": {"name": "MPLS", "active": True}}, "lan": {...}}
    
    Example:
        labels = get_all_labels()
        wan_labels = labels['wan']
        lan_labels = labels['lan']
    """
    response = get_all_labels_type(active=active_only if active_only else None)
    return response if isinstance(response, dict) else {'wan': {}, 'lan': {}}


def get_wan_labels(active_only=True, name_to_id=True):
    """
    Get WAN interface labels
    
    Endpoint: GET /gms/interfaceLabels?type=wan
    
    Parameters:
        active_only (bool, optional): If True, only return active labels (default: True)
        name_to_id (bool, optional): If True, return {name: id} dict, else {id: name} (default: True)
    
    Returns:
        dict: WAN labels mapping
              name_to_id=True: {"MPLS": "1", "Internet": "2"}
              name_to_id=False: {"1": "MPLS", "2": "Internet"}
    
    Example:
        wan_labels = get_wan_labels()
        mpls_id = wan_labels.get('MPLS')
    """
    labels = get_all_labels(active_only=active_only)
    wan_labels = labels.get('wan', {})
    
    result = {}
    for label_id, label_info in wan_labels.items():
        if not active_only or label_info.get('active'):
            if name_to_id:
                result[label_info['name']] = label_id
            else:
                result[label_id] = label_info['name']
    return result


def get_lan_labels(active_only=True, name_to_id=True):
    """
    Get LAN interface labels
    
    Endpoint: GET /gms/interfaceLabels?type=lan
    
    Parameters:
        active_only (bool, optional): If True, only return active labels (default: True)
        name_to_id (bool, optional): If True, return {name: id} dict, else {id: name} (default: True)
    
    Returns:
        dict: LAN labels mapping
              name_to_id=True: {"Voice": "4", "Data": "5"}
              name_to_id=False: {"4": "Voice", "5": "Data"}
    
    Example:
        lan_labels = get_lan_labels()
        voice_id = lan_labels.get('Voice')
    """
    labels = get_all_labels(active_only=active_only)
    lan_labels = labels.get('lan', {})
    
    result = {}
    for label_id, label_info in lan_labels.items():
        if not active_only or label_info.get('active'):
            if name_to_id:
                result[label_info['name']] = label_id
            else:
                result[label_id] = label_info['name']
    return result


def get_label_id_by_name(label_name):
    """
    Get label ID by label name (searches both WAN and LAN labels)
    
    Endpoint: GET /gms/interfaceLabels
    
    Parameters:
        label_name (str, required): Label name to find
    
    Returns:
        str: Label ID if found, None otherwise
    
    Example:
        mpls_id = get_label_id_by_name("MPLS")
        if mpls_id:
            print(f"MPLS label ID: {mpls_id}")
    """
    labels = get_all_labels(active_only=False)
    
    # Search in WAN labels
    for label_id, label_info in labels.get('wan', {}).items():
        if label_info.get('name') == label_name:
            return label_id
    
    # Search in LAN labels
    for label_id, label_info in labels.get('lan', {}).items():
        if label_info.get('name') == label_name:
            return label_id
    
    return None


def get_label_name_by_id(label_id):
    """
    Get label name by label ID (searches both WAN and LAN labels)
    
    Endpoint: GET /gms/interfaceLabels
    
    Parameters:
        label_id (str, required): Label ID to find
    
    Returns:
        str: Label name if found, None otherwise
    
    Example:
        label_name = get_label_name_by_id("1")
        print(f"Label 1 is: {label_name}")
    """
    labels = get_all_labels(active_only=False)
    
    # Search in WAN labels
    if label_id in labels.get('wan', {}):
        return labels['wan'][label_id].get('name')
    
    # Search in LAN labels
    if label_id in labels.get('lan', {}):
        return labels['lan'][label_id].get('name')
    
    return None


def get_label_ids_by_names(label_names):
    """
    Get label IDs for a list of label names
    
    Endpoint: GET /gms/interfaceLabels
    
    Parameters:
        label_names (list, required): List of label names
    
    Returns:
        list: List of label IDs in the same order as input names
              Returns None for names not found
    
    Example:
        label_ids = get_label_ids_by_names(["MPLS", "Internet", "Voice"])
        # Returns: ["1", "2", "4"]
    """
    labels = get_all_labels(active_only=False)
    
    result = []
    for label_name in label_names:
        label_id = None
        
        # Search in WAN labels
        for lid, linfo in labels.get('wan', {}).items():
            if linfo.get('name') == label_name:
                label_id = lid
                break
        
        # Search in LAN labels if not found in WAN
        if label_id is None:
            for lid, linfo in labels.get('lan', {}).items():
                if linfo.get('name') == label_name:
                    label_id = lid
                    break
        
        result.append(label_id)
    
    return result


def label_exists(label_name):
    """
    Check if a label exists by name
    
    Endpoint: GET /gms/interfaceLabels
    
    Parameters:
        label_name (str, required): Label name to check
    
    Returns:
        bool: True if label exists, False otherwise
    
    Example:
        if label_exists("MPLS"):
            print("MPLS label exists")
    """
    return get_label_id_by_name(label_name) is not None


def set_interface_labels(wan_labels=None, lan_labels=None, delete_dependencies=False):
    """
    Set interface labels on the orchestrator (replaces current configuration)
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        wan_labels (dict, optional): WAN labels configuration
                                     Format: {"1": {"name": "MPLS", "active": True, "topology": 0}}
        lan_labels (dict, optional): LAN labels configuration
                                     Format: {"4": {"name": "Voice", "active": True, "topology": 0}}
        delete_dependencies (bool, optional): Delete labels from port profiles using them (default: False)
    
    Returns:
        Response data and status code
    
    Example:
        wan = {"1": {"name": "MPLS1", "active": True, "topology": 0},
               "2": {"name": "INET1", "active": True, "topology": 0}}
        lan = {"4": {"name": "Voice", "active": True, "topology": 0}}
        set_interface_labels(wan_labels=wan, lan_labels=lan)
    """
    return add_save_interface(
        deleteDependencies=delete_dependencies,
        wan=wan_labels,
        lan=lan_labels
    )


def create_default_labels(wan_names=None, lan_names=None):
    """
    Create default interface labels with standard naming
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        wan_names (list, optional): WAN label names (default: ["MPLS", "Internet", "LTE"])
        lan_names (list, optional): LAN label names (default: ["Voice", "Data"])
    
    Returns:
        Response data and status code
    
    Example:
        # Create default labels
        create_default_labels()
        
        # Create custom labels
        create_default_labels(
            wan_names=["MPLS1", "INET1", "LTE", "MPLS2", "INET2"],
            lan_names=["Voice", "Data", "Guest"]
        )
    """
    wan_names = wan_names or ["MPLS", "Internet", "LTE"]
    lan_names = lan_names or ["Voice", "Data"]
    
    wan_labels = {}
    for i, name in enumerate(wan_names, start=1):
        wan_labels[str(i)] = {"name": name, "active": True, "topology": 0}
    
    lan_labels = {}
    # LAN labels typically start from ID 4 (after WAN labels)
    start_id = len(wan_names) + 1
    for i, name in enumerate(lan_names, start=start_id):
        lan_labels[str(i)] = {"name": name, "active": True, "topology": 0}
    
    return set_interface_labels(wan_labels=wan_labels, lan_labels=lan_labels)


def rename_interface_labels(label_names):
    """
    Rename interface labels and push to appliances
    
    This function updates the labels based on the provided list. First N labels are WAN,
    remaining are LAN labels.
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_names (list, required): List of label names
                                      First 3 typically WAN, rest LAN
                                      Example: ["MPLS", "Internet", "LTE", "Voice", "Data"]
    
    Returns:
        Response data and status code
    
    Example:
        # Standard 5 labels
        rename_interface_labels(["MPLS", "Internet", "LTE", "Voice", "Data"])
        
        # Extended labels
        rename_interface_labels(["MPLS1", "INET1", "LTE", "Voice", "Data", "MPLS2", "INET2"])
    """
    current_labels = get_all_labels(active_only=True)
    current_wan = list(get_wan_labels(active_only=True, name_to_id=False).values())
    current_lan = list(get_lan_labels(active_only=True, name_to_id=False).values())
    current_all = current_wan + current_lan
    
    # Only update if labels are different
    if sorted(label_names) == sorted(current_all):
        logger.info("Labels already match, skipping rename")
        return None
    
    # Determine split between WAN and LAN - typically first 3 are WAN
    # But we can be smart and check if there are more WAN labels needed
    num_wan = 3  # Default
    if len(label_names) > 5:
        # If more than 5 labels, assume additional ones are WAN
        num_wan = len(label_names) - 2  # Keep last 2 as LAN
    
    wan_labels = {}
    lan_labels = {}
    
    for i, name in enumerate(label_names, start=1):
        label_config = {"name": name, "active": True, "topology": 0}
        if i <= num_wan:
            wan_labels[str(i)] = label_config
        else:
            lan_labels[str(i)] = label_config
    
    response = set_interface_labels(wan_labels=wan_labels, lan_labels=lan_labels)
    
    # Push labels to all appliances
    push_labels_to_appliances()
    
    return response


def push_labels_to_appliances(appliance_ids=None):
    """
    Push interface labels to appliances
    
    Endpoint: POST /interfaceLabels?nePk={nePk}
    
    Parameters:
        appliance_ids (list, optional): List of appliance IDs (nePk values)
                                        If None, pushes to all appliances
    
    Returns:
        dict: Results of push operations {appliance_id: response}
    
    Example:
        # Push to all appliances
        push_labels_to_appliances()
        
        # Push to specific appliances
        push_labels_to_appliances(appliance_ids=["0.NE", "1.NE"])
    """
    if appliance_ids is None:
        # Get all appliances
        from api.common.gmsrestsession import getGmsRestSession, GmsRestURL
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        appliance_ids = [app['nePk'] for app in appliances] if appliances else []
    
    results = {}
    for appliance_id in appliance_ids:
        try:
            response = add_pushes_active(nePk=appliance_id)
            results[appliance_id] = response
        except Exception as e:
            logger.warning(f"Failed to push labels to appliance {appliance_id}: {e}")
            results[appliance_id] = None
    
    return results


def get_wan_label_ids(active_only=True):
    """
    Get list of WAN label IDs
    
    Endpoint: GET /gms/interfaceLabels?type=wan
    
    Parameters:
        active_only (bool, optional): If True, only return active label IDs (default: True)
    
    Returns:
        list: List of WAN label IDs
    
    Example:
        wan_ids = get_wan_label_ids()
        # Returns: ["1", "2", "3"]
    """
    wan_labels = get_wan_labels(active_only=active_only, name_to_id=False)
    return list(wan_labels.keys())


def get_lan_label_ids(active_only=True):
    """
    Get list of LAN label IDs
    
    Endpoint: GET /gms/interfaceLabels?type=lan
    
    Parameters:
        active_only (bool, optional): If True, only return active label IDs (default: True)
    
    Returns:
        list: List of LAN label IDs
    
    Example:
        lan_ids = get_lan_label_ids()
        # Returns: ["4", "5"]
    """
    lan_labels = get_lan_labels(active_only=active_only, name_to_id=False)
    return list(lan_labels.keys())


def get_primary_wan_labels(count=2):
    """
    Get the first N primary WAN label IDs (commonly used for overlays)
    
    Endpoint: GET /gms/interfaceLabels?type=wan
    
    Parameters:
        count (int, optional): Number of primary labels to return (default: 2)
    
    Returns:
        list: List of primary WAN label IDs
    
    Example:
        primary_labels = get_primary_wan_labels(count=2)
        # Returns: ["1", "2"] (first 2 WAN labels)
        
        # Use in overlay creation
        overlay_config['wanPorts']['primary'] = get_primary_wan_labels()
    """
    wan_ids = get_wan_label_ids(active_only=True)
    return wan_ids[:count] if len(wan_ids) >= count else wan_ids


def deactivate_label(label_name):
    """
    Deactivate a specific label by name
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_name (str, required): Label name to deactivate
    
    Returns:
        Response data and status code, or None if label not found
    
    Example:
        deactivate_label("LTE")
    """
    labels = get_all_labels(active_only=False)
    label_id = get_label_id_by_name(label_name)
    
    if not label_id:
        logger.warning(f"Label '{label_name}' not found")
        return None
    
    # Determine if WAN or LAN
    is_wan = label_id in labels.get('wan', {})
    
    # Update the label to inactive
    if is_wan:
        labels['wan'][label_id]['active'] = False
    else:
        labels['lan'][label_id]['active'] = False
    
    return set_interface_labels(wan_labels=labels.get('wan'), lan_labels=labels.get('lan'))


def activate_label(label_name):
    """
    Activate a specific label by name
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_name (str, required): Label name to activate
    
    Returns:
        Response data and status code, or None if label not found
    
    Example:
        activate_label("LTE")
    """
    labels = get_all_labels(active_only=False)
    label_id = get_label_id_by_name(label_name)
    
    if not label_id:
        logger.warning(f"Label '{label_name}' not found")
        return None
    
    # Determine if WAN or LAN
    is_wan = label_id in labels.get('wan', {})
    
    # Update the label to active
    if is_wan:
        labels['wan'][label_id]['active'] = True
    else:
        labels['lan'][label_id]['active'] = True
    
    return set_interface_labels(wan_labels=labels.get('wan'), lan_labels=labels.get('lan'))


def delete_interface_label(label_name):
    """
    Delete a specific interface label by name
    
    This removes the label from the configuration entirely (not just deactivating it).
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_name (str, required): Label name to delete
    
    Returns:
        Response data and status code, or None if label not found
    
    Example:
        # Delete a specific label
        delete_interface_label("LTE")
    """
    labels = get_all_labels(active_only=False)
    label_id = get_label_id_by_name(label_name)
    
    if not label_id:
        logger.warning(f"Label '{label_name}' not found")
        return None
    
    # Determine if WAN or LAN and remove it
    is_wan = label_id in labels.get('wan', {})
    
    if is_wan:
        if label_id in labels['wan']:
            del labels['wan'][label_id]
            logger.info(f"Deleted WAN label '{label_name}' (ID: {label_id})")
    else:
        if label_id in labels['lan']:
            del labels['lan'][label_id]
            logger.info(f"Deleted LAN label '{label_name}' (ID: {label_id})")
    
    # Update the configuration with the label removed
    return set_interface_labels(wan_labels=labels.get('wan'), lan_labels=labels.get('lan'))


def delete_interface_label_by_id(label_id, label_type=None):
    """
    Delete a specific interface label by ID
    
    This removes the label from the configuration entirely.
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_id (str, required): Label ID to delete
        label_type (str, optional): Label type ('wan' or 'lan'). If None, searches both
    
    Returns:
        Response data and status code, or None if label not found
    
    Example:
        # Delete label by ID
        delete_interface_label_by_id("3")
        
        # Delete with explicit type (more efficient)
        delete_interface_label_by_id("3", label_type="wan")
    """
    labels = get_all_labels(active_only=False)
    
    deleted = False
    
    # If type specified, only delete from that type
    if label_type == 'wan':
        if label_id in labels.get('wan', {}):
            label_name = labels['wan'][label_id].get('name', label_id)
            del labels['wan'][label_id]
            logger.info(f"Deleted WAN label '{label_name}' (ID: {label_id})")
            deleted = True
    elif label_type == 'lan':
        if label_id in labels.get('lan', {}):
            label_name = labels['lan'][label_id].get('name', label_id)
            del labels['lan'][label_id]
            logger.info(f"Deleted LAN label '{label_name}' (ID: {label_id})")
            deleted = True
    else:
        # Search both WAN and LAN
        if label_id in labels.get('wan', {}):
            label_name = labels['wan'][label_id].get('name', label_id)
            del labels['wan'][label_id]
            logger.info(f"Deleted WAN label '{label_name}' (ID: {label_id})")
            deleted = True
        elif label_id in labels.get('lan', {}):
            label_name = labels['lan'][label_id].get('name', label_id)
            del labels['lan'][label_id]
            logger.info(f"Deleted LAN label '{label_name}' (ID: {label_id})")
            deleted = True
    
    if not deleted:
        logger.warning(f"Label ID '{label_id}' not found")
        return None
    
    # Update the configuration with the label removed
    return set_interface_labels(wan_labels=labels.get('wan'), lan_labels=labels.get('lan'))


def delete_all_interface_labels(label_type=None):
    """
    Delete all interface labels or all labels of a specific type
    
    Endpoint: POST /gms/interfaceLabels
    
    Parameters:
        label_type (str, optional): Type to delete ('wan' or 'lan'). If None, deletes all
    
    Returns:
        Response data and status code
    
    Example:
        # Delete all WAN labels
        delete_all_interface_labels(label_type='wan')
        
        # Delete all labels (both WAN and LAN)
        delete_all_interface_labels()
    """
    labels = get_all_labels(active_only=False)
    
    if label_type == 'wan':
        labels['wan'] = {}
        logger.info("Deleted all WAN labels")
    elif label_type == 'lan':
        labels['lan'] = {}
        logger.info("Deleted all LAN labels")
    else:
        labels['wan'] = {}
        labels['lan'] = {}
        logger.info("Deleted all WAN and LAN labels")
    
    return set_interface_labels(wan_labels=labels.get('wan'), lan_labels=labels.get('lan'))
