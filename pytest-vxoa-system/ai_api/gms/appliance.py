"""
Appliance REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: appliance

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_approved_appliances: Get all approved appliances
    - change_appliance_group: Change appliance(s) group
    - change_appliance_password: Change admin password on appliance
    - get_discovered_appliances: Get all discovered appliances
    - approve_discovered_appliances: Approve discovered appliances
    - deny_discovered_appliances: Deny discovered appliances
    - get_denied_appliances: Get all denied appliances
    - get_appliance_info: Get appliance information by primary key
    - delete_appliance: Delete an appliance from network
    - rediscover_appliance: Trigger appliance rediscovery
    ... (see code for full list of 37 functions)
    
    Helper Functions:
    - get_appliance_by_hostname: Get appliance by hostname
    - get_appliance_by_serial: Get appliance by serial number
    - appliance_exists_by_hostname: Check if appliance exists
    - approve_appliance_by_hostname: Approve appliance by hostname
    - deny_appliance_by_hostname: Deny appliance by hostname
    - get_appliance_primary_key: Get appliance primary key (e.g., "1.NE")
    - get_appliance_nepks: Get nePks for list of appliances
    - delete_appliance_by_hostname: Delete appliance by hostname
"""

import logging
from typing import Optional, List, Dict, Any, Union
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_approved_appliances() -> dict:
    """
    Get all approved appliances.
    
    Returns:
        dict: Dictionary of approved appliances keyed by primary key (e.g., "1.NE")
        
    Example:
        >>> approved = get_approved_appliances()
        >>> for pk, appliance in approved.items():
        ...     print(f"{pk}: {appliance.get('hostName')}")
    """
    logger.debug("Retrieving all approved appliances")
    url = GmsRestURL.APPLIANCE_APPROVED
    
    result = getGmsRestSession(url)
    logger.info(f"Retrieved {len(result) if isinstance(result, dict) else 0} approved appliances")
    return result


def change_appliance_group(group_pk: str, ne_pks: List[str]) -> dict:
    """
    Change one or more appliances' group.
    
    Args:
        group_pk: Group primary key (target group ID)
        ne_pks: Array of appliance primary keys (e.g., ["1.NE", "2.NE"])
    
    Returns:
        dict: API response
        
    Example:
        >>> change_appliance_group("5", ["1.NE", "2.NE"])
    """
    logger.info(f"Changing group to {group_pk} for {len(ne_pks)} appliance(s)")
    url = f"{GmsRestURL.APPLIANCE_CHANGE_GROUP}?groupPk={group_pk}"
    
    payload = {
        "nePks": ne_pks,
    }
    
    return postGmsRestSession(url, payload)


def change_user_password_appliance(
    ne_pk: str,
    username: str,
    password: str = "",
) -> dict:
    """
    Change a user's password on appliance.
    
    Args:
        ne_pk: The nepk of the appliance
        username: The username you want to change the password for
        password: The new password for the user
    
    Returns:
        dict: API response
    """
    logger.info(f"Changing password for user '{username}' on appliance {ne_pk}")
    url = f"{GmsRestURL.APPLIANCE_CHANGEPASSWORD}?nePk={ne_pk}&username={username}"
    
    payload = {
        "password": password,
    }
    
    return postGmsRestSession(url, payload)


def get_cached_custom_tag_list(ne_pk: Optional[str] = None) -> dict:
    """
    Get cached custom tag list for appliances.
    
    Args:
        ne_pk: Optional appliance primary key. If provided, gets tags for specific appliance.
               If omitted, gets tags for all appliances.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_CUSTOMTAGMETA
    if ne_pk:
        url = f"{url}?nePk={ne_pk}"
    
    return getGmsRestSession(url)


def delete_rediscovery(ne_pk: str) -> dict:
    """
    Delete for rediscovery.
    
    Args:
        ne_pk: Appliance primary key
    
    Returns:
        dict: API response
    """
    logger.debug(f"Deleting appliance {ne_pk} for rediscovery")
    url = f"{GmsRestURL.APPLIANCE_DELETE_FOR_DISCOVERY}?nePk={ne_pk}"
    
    return deleteGmsRestSession(url)


def get_denied_appliances() -> dict:
    """
    Get all denied appliances.
    
    Returns:
        dict: Dictionary of denied appliances
        
    Example:
        >>> denied = get_denied_appliances()
    """
    logger.debug("Retrieving all denied appliances")
    url = GmsRestURL.APPLIANCE_DENIED
    
    result = getGmsRestSession(url)
    logger.info(f"Retrieved {len(result) if isinstance(result, dict) else 0} denied appliances")
    return result


def delete_denied_appliances(
    denied_appliance_portal_object_id: Optional[List[str]] = None,
) -> dict:
    """
    Delete denied appliances.
    
    Args:
        denied_appliance_portal_object_id: Array of denied appliance portalObjectId.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_DENIED_DELETE
    
    payload = {
        "DeniedAppliancePortalObjectId": denied_appliance_portal_object_id,
    }
    
    return postGmsRestSession(url, payload)


def get_discovered_appliances() -> dict:
    """
    Get all discovered appliances (not yet approved or denied).
    
    Returns:
        dict: Dictionary of discovered appliances
        
    Example:
        >>> discovered = get_discovered_appliances()
        >>> for appliance in discovered.values():
        ...     print(f"Found: {appliance.get('hostName')} at {appliance.get('applianceIp')}")
    """
    logger.debug("Retrieving all discovered appliances")
    url = GmsRestURL.APPLIANCE_DISCOVERED
    
    result = getGmsRestSession(url)
    logger.info(f"Retrieved {len(result) if isinstance(result, dict) else 0} discovered appliances")
    return result


def add_discovered_appliances_orchestrator(
    id: str,
    latitude: float = 0.0,
    longitude: float = 0.0,
) -> dict:
    """
    Add discovered appliances to Orchestrator
    
    Args:
        id: The Orchestrator Group ID to add the appliance to.
        latitude: Optional - the latitude of the coordinates of the appliance's address
        longitude: Optional - the longitude of the coordinates of the appliance's address
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_DISCOVERED_ADD
    
    payload = {
        "id": id,
        "latitude": latitude,
        "longitude": longitude,
    }
    
    return postGmsRestSession(url, payload)


def add_and_approve_discovered_appliances(
    id: str,
    latitude: float = 0.0,
    longitude: float = 0.0,
) -> dict:
    """
    Add and approve discovered appliances.
    
    Args:
        id: The Orchestrator Group ID to add the appliance to.
        latitude: Optional - the latitude of the coordinates of the appliance's address
        longitude: Optional - the longitude of the coordinates of the appliance's address
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_DISCOVERED_APPROVE
    
    payload = {
        "id": id,
        "latitude": latitude,
        "longitude": longitude,
    }
    
    return postGmsRestSession(url, payload)


def delete_discovered_appliances(portal_object_id: str) -> dict:
    """
    Delete discovered appliances.
    
    Args:
        portal_object_id: Portal object ID of the discovered appliance
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting discovered appliance {portal_object_id}")
    url = f"{GmsRestURL.APPLIANCE_DISCOVERED_DELETE}?portalObjectId={portal_object_id}"
    
    return deleteGmsRestSession(url)


def add_deny_discovered_appliances(id: str) -> dict:
    """
    Deny discovered appliances.
    
    Args:
        id: Primary key of the discovered appliance
    
    Returns:
        dict: API response
    """
    logger.info(f"Denying discovered appliance {id}")
    url = f"{GmsRestURL.APPLIANCE_DISCOVERED_DENY}?id={id}"
    
    return postGmsRestSession(url, {})


def update_trigger_discovered_appliances_update(
) -> dict:
    """
    Trigger discovered appliances update
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_DISCOVERED_UPDATE
    
    return putGmsRestSession(url, {})


def get_dns_cache_configurations(ne_pk: str, cached: bool = True) -> dict:
    """
    Gets DNS Cache configurations
    
    Args:
        ne_pk: Device key assigned by Orchestrator (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving DNS cache configurations for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.APPLIANCE_DNSCACHE_CONFIG}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_cached_peer_appliances(
) -> dict:
    """
    To get cached HA peer data for all appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_HAPEERMETA
    
    return getGmsRestSession(url)


def get_cached_interface_list_appliances(
) -> dict:
    """
    To get cached interface list for all appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_INTERFACEMETA
    
    return getGmsRestSession(url)


def delete_relative_record_pppoe_name(ne_pk: str, pppoe_name: str) -> dict:
    """
    Delete the relative record of PPPoE name from the appliance PPPoE list
    
    Args:
        ne_pk: Internal Id of the appliance
        pppoe_name: PPPoE name to delete
    
    Returns:
        dict: API response
    """
    logger.debug(f"Deleting PPPoE name '{pppoe_name}' from appliance {ne_pk}")
    url = f"{GmsRestURL.APPLIANCE_PPPOE}?nePk={ne_pk}&pppoeName={pppoe_name}"
    
    return deleteGmsRestSession(url)


def get_pppoe_list_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get PPPoE list from appliance
    
    Args:
        ne_pk: Internal Id of the appliance
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving PPPoE list for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.APPLIANCE_PPPOELIST}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def list_appliances_appliance_primary_keys(
) -> dict:
    """
    Lists appliances ( appliance primary keys) that are queued on the Orchestrator for deletion.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_QUEUEDFORDELETION
    
    return getGmsRestSession(url)


def add_discover_denied_appliance(id: str) -> dict:
    """
    Discover denied appliance.
    
    Args:
        id: Primary key - ID of the discovered appliance
    
    Returns:
        dict: API response
    """
    logger.info(f"Rediscovering denied appliance {id}")
    url = f"{GmsRestURL.APPLIANCE_REDISCOVER_APPLIANCE}?id={id}"
    
    return postGmsRestSession(url, {})


def delete_communicate_with_appliance_delete_apis(ne_pk: str, url: str) -> dict:
    """
    To communicate with appliance DELETE APIs directly.
    
    Args:
        ne_pk: The nepk of the appliance
        url: The API url part behind 'rest/json/' of the appliance
    
    Returns:
        dict: API response
    """
    logger.debug(f"Communicating with appliance {ne_pk} DELETE API: {url}")
    full_url = f"{GmsRestURL.APPLIANCE_REST}?nePk={ne_pk}&url={url}"
    
    return deleteGmsRestSession(full_url)


def get_communicate_with_appliance_get_apis(ne_pk: str, url: str) -> dict:
    """
    To communicate with appliance GET APIs directly.
    
    Args:
        ne_pk: The nepk of the appliance
        url: The API url part behind 'rest/json/' of the appliance
    
    Returns:
        dict: API response
    """
    logger.debug(f"Communicating with appliance {ne_pk} GET API: {url}")
    full_url = f"{GmsRestURL.APPLIANCE_REST}?nePk={ne_pk}&url={url}"
    
    return getGmsRestSession(full_url)


def add_communicate_with_appliance_post_apis(ne_pk: str, url: str, payload: Optional[Dict[str, Any]] = None) -> dict:
    """
    To communicate with appliance POST APIs directly.
    
    Args:
        ne_pk: The nepk of the appliance
        url: The API url part behind 'rest/json/' of the appliance
        payload: Optional request body data
    
    Returns:
        dict: API response
    """
    logger.debug(f"Communicating with appliance {ne_pk} POST API: {url}")
    full_url = f"{GmsRestURL.APPLIANCE_REST}?nePk={ne_pk}&url={url}"
    
    return postGmsRestSession(full_url, payload if payload is not None else {})


def get_stats_config_which_will(
) -> dict:
    """
    To get stats config which will be synchronized to appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_STATSCONFIG
    
    return getGmsRestSession(url)


def modify_stats_config_which_will(
    app: Dict[str, Any],
    dns: Dict[str, Any],
    flows_csv_enable: bool,
    ip: Dict[str, Any],
    minute_retention: int,
    port: Dict[str, Any],
    vertical_retention: int,
) -> dict:
    """
    To modify stats config which will be synchronized to appliances.
    
    Args:
        app: No description
        dns: No description
        flows_csv_enable: Need some description here....
        ip: No description
        minute_retention: The setting of how many minutes of minute stats this appliance will keep
        port: No description
        vertical_retention: The setting of how many days of vertical stats this appliance will keep
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_STATSCONFIG
    
    payload = {
        "app": app,
        "dns": dns,
        "flows_csv_enable": flows_csv_enable,
        "ip": ip,
        "minuteRetention": minute_retention,
        "port": port,
        "verticalRetention": vertical_retention,
    }
    
    return postGmsRestSession(url, payload)


def get_default_stats_config_which(
) -> dict:
    """
    To get default stats config which will be synchronized to appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_STATSCONFIG_DEFAULT
    
    return getGmsRestSession(url)


def get_cached_zone_list_appliances(
) -> dict:
    """
    To get cached zone list for all appliances.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_ZONELISTMETA
    
    return getGmsRestSession(url)


def delete_appliance_network(ne_pk: str) -> dict:
    """
    Delete an appliance from network.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting appliance {ne_pk} from network")
    url = f"{GmsRestURL.APPLIANCE}?nePk={ne_pk}"
    
    return deleteGmsRestSession(url)


def get_appliance(
) -> dict:
    """
    Get appliance information
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE
    
    return getGmsRestSession(url)


def modify_appliance_address_username_password(
    ne_pk: str,
    ip: str,
    network_role: str,
    password: str,
    user_name: str,
    web_protocol_type: int,
) -> dict:
    """
    Modify an appliance's IP address, username, password, networkRole, and webProtocol.
    
    Args:
        ne_pk: Appliance primary key
        ip: the IP address of this appliance
        network_role: the network role the appliance is configured in Orchestrator. spoke = 0, hub ...
        password: the password for logging on to this appliance
        user_name: the username for logging on to this appliance
        web_protocol_type: protocol used by Orchestrator to talk to appliance. Http = 1, Https = 2, Both...
    
    Returns:
        dict: API response
    """
    logger.info(f"Modifying appliance {ne_pk} address and credentials")
    url = f"{GmsRestURL.APPLIANCE}?nePk={ne_pk}"
    
    payload = {
        "IP": ip,
        "networkRole": network_role,
        "password": password,
        "userName": user_name,
        "webProtocolType": web_protocol_type,
    }
    
    return postGmsRestSession(url, payload)


def get_scalar_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get scalar data of an appliance
    
    Args:
        ne_pk: Device key assigned by Orchestrator (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving scalar data for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.APPLIANCE_SCALARS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_shell_access_setting_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get shell access setting of appliance
    
    Args:
        ne_pk: Device key assigned by Orchestrator (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving shell access setting for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.APPLIANCE_SHELL_SHELLACCESSSETTING}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Domain-specific appliance management
# ============================================================================


def get_appliance_by_hostname(hostname: str) -> Optional[Dict[str, Any]]:
    """
    Get appliance by hostname.
    
    Searches approved, discovered, and denied appliances.
    
    Args:
        hostname: Appliance hostname
    
    Returns:
        dict: Appliance data with primary key if found, None otherwise
    
    Example:
        >>> appliance = get_appliance_by_hostname("branch-01")
        >>> if appliance:
        ...     print(f"Found at: {appliance.get('applianceIp')}")
    """
    logger.debug(f"Looking up appliance by hostname: {hostname}")
    
    # Search in approved appliances first
    approved = get_approved_appliances()
    if isinstance(approved, dict):
        for pk, appliance in approved.items():
            if isinstance(appliance, dict) and appliance.get("hostName") == hostname:
                logger.debug(f"Found approved appliance '{hostname}' with PK: {pk}")
                return {"primaryKey": pk, **appliance}
    
    # Search in discovered appliances
    discovered = get_discovered_appliances()
    if isinstance(discovered, dict):
        for pk, appliance in discovered.items():
            if isinstance(appliance, dict) and appliance.get("hostName") == hostname:
                logger.debug(f"Found discovered appliance '{hostname}'")
                return {"primaryKey": pk, "status": "discovered", **appliance}
    
    logger.debug(f"Appliance '{hostname}' not found")
    return None


def get_appliance_by_serial(serial: str) -> Optional[Dict[str, Any]]:
    """
    Get appliance by serial number.
    
    Args:
        serial: Appliance serial number
    
    Returns:
        dict: Appliance data if found, None otherwise
    
    Example:
        >>> appliance = get_appliance_by_serial("EC1234567890")
    """
    logger.debug(f"Looking up appliance by serial: {serial}")
    
    approved = get_approved_appliances()
    if isinstance(approved, dict):
        for pk, appliance in approved.items():
            if isinstance(appliance, dict) and appliance.get("serialNumber") == serial:
                logger.debug(f"Found appliance with serial '{serial}' with PK: {pk}")
                return {"primaryKey": pk, **appliance}
    
    logger.debug(f"Appliance with serial '{serial}' not found")
    return None


def appliance_exists_by_hostname(hostname: str) -> bool:
    """
    Check if appliance exists by hostname.
    
    Args:
        hostname: Appliance hostname
    
    Returns:
        bool: True if exists, False otherwise
    
    Example:
        >>> if appliance_exists_by_hostname("branch-01"):
        ...     print("Appliance found")
    """
    result = get_appliance_by_hostname(hostname)
    exists = result is not None
    logger.debug(f"Appliance '{hostname}' exists: {exists}")
    return exists


def get_appliance_primary_key(hostname: str) -> Optional[str]:
    """
    Get appliance primary key by hostname.
    
    Args:
        hostname: Appliance hostname
    
    Returns:
        str: Primary key (e.g., "1.NE") if found, None otherwise
    
    Example:
        >>> pk = get_appliance_primary_key("branch-01")
        >>> if pk:
        ...     print(f"Primary key: {pk}")
    """
    logger.debug(f"Getting primary key for appliance: {hostname}")
    appliance = get_appliance_by_hostname(hostname)
    if appliance:
        pk = appliance.get("primaryKey")
        logger.debug(f"Primary key for '{hostname}': {pk}")
        return pk
    return None


def get_appliance_nepks(appliances: List[Union[str, Dict[str, Any]]]) -> List[str]:
    """
    Get appliance nePks for a list of appliances.
    
    This helper function is commonly used when you need to convert appliance
    hostnames or testbed appliance objects to nePk format required by GMS APIs
    (e.g., for overlay association, group changes, etc.).
    
    Args:
        appliances: List of appliance hostnames (strings) or appliance objects
                    (dicts with 'name' or 'hostName' key)
    
    Returns:
        list: List of nePk values in same order as input (e.g., ["1.NE", "2.NE"])
              Returns empty list if no appliances found or on error.
    
    Example:
        >>> # Using hostnames
        >>> nepks = get_appliance_nepks(["hub-01", "spoke-01"])
        >>> print(nepks)  # ["1998.NE", "1863.NE"]
        >>> 
        >>> # Using appliance objects from testbed
        >>> test_appliances = [{"name": "hub-01"}, {"name": "spoke-01"}]
        >>> nepks = get_appliance_nepks(test_appliances)
    """
    logger.debug(f"Getting nePks for {len(appliances)} appliance(s)")
    
    # Get all appliances from GMS using direct call
    all_gms_appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
    if not all_gms_appliances or not isinstance(all_gms_appliances, list):
        logger.error(f"Failed to retrieve appliances from GMS. Got type: {type(all_gms_appliances)}")
        return []
    
    logger.debug(f"Retrieved {len(all_gms_appliances)} appliances from GMS")
    
    appliance_nepks = []
    
    for ap in appliances:
        # Extract hostname from string or dict
        if isinstance(ap, str):
            ap_name = ap
        elif isinstance(ap, dict):
            ap_name = ap.get('name') or ap.get('hostName', '')
        else:
            logger.warning(f"Invalid appliance type: {type(ap)}")
            continue
        
        if not ap_name:
            logger.warning(f"Empty appliance name in object: {ap}")
            continue
        
        logger.debug(f"Looking for appliance: '{ap_name}'")
        
        # Find matching GMS appliance by hostname (case-insensitive)
        found = False
        for gms_ap in all_gms_appliances:
            if isinstance(gms_ap, dict):
                gms_hostname = gms_ap.get('hostName', '')
                if gms_hostname.lower() == ap_name.lower():
                    nepk = gms_ap.get('nePk')
                    if nepk:
                        appliance_nepks.append(nepk)
                        logger.debug(f"Found nePk '{nepk}' for appliance '{ap_name}'")
                        found = True
                    else:
                        logger.warning(f"Appliance '{ap_name}' found but has no nePk field")
                    break
        
        if not found:
            logger.warning(f"Could not find nePk for appliance '{ap_name}' in GMS")
            # Log available hostnames for debugging
            available_hostnames = [gms_ap.get('hostName', 'N/A') for gms_ap in all_gms_appliances if isinstance(gms_ap, dict)]
            logger.debug(f"Available appliances in GMS: {available_hostnames}")
    
    logger.info(f"Retrieved {len(appliance_nepks)} nePk(s) out of {len(appliances)} requested")
    return appliance_nepks


def delete_appliance_by_hostname(hostname: str) -> Optional[dict]:
    """
    Delete appliance by hostname.
    
    Args:
        hostname: Appliance hostname
    
    Returns:
        dict: API response if appliance found and deleted, None otherwise
    
    Example:
        >>> result = delete_appliance_by_hostname("branch-01")
    """
    logger.info(f"Deleting appliance by hostname: {hostname}")
    pk = get_appliance_primary_key(hostname)
    if pk:
        result = delete_appliance_network(pk)
        logger.debug(f"Appliance '{hostname}' deleted")
        return result
    else:
        logger.warning(f"Appliance '{hostname}' not found for deletion")
        return None
