"""
Tunnel REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: tunnel

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_multiple_tunnels: Add multiple tunnels in one shot.
    - set_tunnels_system_provided: Set all tunnels on the system to the settings provided.
    - delete_multiple_tunnels: Delete multiple tunnels in one shot.
    - get_multiple_tunnels: Get multiple tunnels in one shot.
    - get_multiple_tunnels_state_one: Get multiple tunnels state in one shot.
    - get_list_interface_addresses_which: Get a list of interface IP addresses which can be used as passthrough tunnel source IP addresses on this appliance.
    - get_find_tunnels_with_matching_aliases: Find tunnels with matching aliases
    - get_current_list_physical_tunnels: Get the current list of physical tunnels
    - get_list_interface_addresses_which_get: Get a list of interface IP addresses which can be used as tunnel source IP addresses on this appliance.
    - get_current_list_tunnels_and: Get the current list of tunnels and their configuration fields only.
    - add_delete_and_modify_tunnels: Add/delete and modify tunnels.
    - delete_tunnel_name: Delete a tunnel by id (name)
    - get_specific_tunnel_name: Get a specific tunnel by id (name)
    - modify_add_single_tunnel_name: Modify or add a single tunnel by id (name)
    - add_start_mtu_discovery_list_input: Start MTU discovery on the list of input tunnels.
    - get_current_list_tunnels_and_get: Get the current list of tunnels and their configuration as well as some state information like uptime and operational state
    - set_ipsec_preshared_key_multiple: Set the ipsec preshared key for multiple tunnels.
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


def add_multiple_tunnels(
    appliance: dict,
    tunnel_name1: Dict[str, Any],
) -> dict:
    """
    Add multiple tunnels in one shot.
    
    Args:
        appliance: Appliance dict object with session
        tunnel_name1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_multiple_tunnels(appliance, tunnel_name1={...})
    """
    logger.debug(f"add_multiple_tunnels(appliance={appliance})")
    
    url = RestURL.ADDMULTIPLETUNNELS
    
    payload = {
        "tunnelName1": tunnel_name1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def set_tunnels_system_provided(
    appliance: dict,
    admin: str = "",
    auto_mtu: bool = False,
    ctrl_pkt: Optional[Dict[str, Any]] = None,
    destination: str = "",
    gre_proto: int = 0,
    ipsec: Optional[Dict[str, Any]] = None,
    ipsec_arc_window: str = "",
    ipsec_enable: bool = False,
    local_vrf: int = 0,
    max_bw: int = 0,
    max_bw_auto: bool = False,
    min_bw: int = 0,
    mode: str = "",
    mtu: int = 0,
    options: int = 0,
    pkt: Optional[Dict[str, Any]] = None,
    source: str = "",
    threshold: Optional[Dict[str, Any]] = None,
    type: str = "",
    udp_dest_port: int = 0,
    udp_flows: int = 0,
    peer_auth_modes: Optional[List[str]] = None,
    ppk_id: str = "",
    ppk_val: str = "",
    ppk_type: int = 0,
    ppk_mandatory: bool = False,
) -> dict:
    """
    Set all tunnels on the system to the settings provided.
    
    Args:
        appliance: Appliance dict object with session
        admin: Admin state of the tunnel - takes two values: 'up' or 'down'.
        auto_mtu: Determines if the tunnel should have auto MTU detection.
        ctrl_pkt: No description
        destination: Destination IP address.
        gre_proto: GRE protocol in the GRE header
        ipsec: No description
        ipsec_arc_window: IPSec ARC Window - not configurable.
        ipsec_enable: A quick shortcut for knowing if tunnel mode is IPSec. You can get the same in...
        local_vrf: Routing segmentation segment ID
        max_bw: If the tunnel max bandwidth is manually configured, use this field and set ma...
        max_bw_auto: If the tunnel max bandwidth needs to be set to auto, this field must be true.
        min_bw: Tunnel minimum bandwidth
        mode: Tunnel mode: it can be one of 'gre', 'udp', 'ipsec'
        mtu: Tunnel MTU. If 'auto_mtu' is false, user must set a specific tunnel mtu value
        options: Not used. Do not send in POST message
        pkt: No description
        source: Source IP address of the tunnel.
        threshold: No description
        type: Not used. Do not send in POST message.
        udp_dest_port: If the tunnel is of type 'udp', the udp port to use.
        udp_flows: If tunnel mode is udp, this field determines how many different udp flows are...
        peer_auth_modes: Authentication modes. 0 - Pre Shared key, 1 - End Entity Certificate, 2 - PPK
        ppk_id: Post-quantum Pre-shared key Id. Mandatory when peerAuthModes is 2.
        ppk_val: Post-quantum Pre-shared key value. Mandatory when peerAuthModes is 2.
        ppk_type: Post-quantum Pre-shared key type. Mandatory when peerAuthModes is 2. 0-Ascii,...
        ppk_mandatory: Fallback case if the peer doesnt support PPK. 
    
    Returns:
        dict: API response
    
    Example:
        >>> set_tunnels_system_provided(appliance)
    """
    logger.debug(f"set_tunnels_system_provided(appliance={appliance})")
    
    url = RestURL.APPLY_TUNNEL_TEMPLATE
    
    payload = {
        "admin": admin,
        "auto_mtu": auto_mtu,
        "ctrl_pkt": ctrl_pkt,
        "destination": destination,
        "gre_proto": gre_proto,
        "ipsec": ipsec,
        "ipsec_arc_window": ipsec_arc_window,
        "ipsec_enable": ipsec_enable,
        "local_vrf": local_vrf,
        "max_bw": max_bw,
        "max_bw_auto": max_bw_auto,
        "min_bw": min_bw,
        "mode": mode,
        "mtu": mtu,
        "options": options,
        "pkt": pkt,
        "source": source,
        "threshold": threshold,
        "type": type,
        "udp_dest_port": udp_dest_port,
        "udp_flows": udp_flows,
        "peerAuthModes": peer_auth_modes,
        "ppk_id": ppk_id,
        "ppk_val": ppk_val,
        "ppk_type": ppk_type,
        "ppk_mandatory": ppk_mandatory,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_tunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete multiple tunnels in one shot.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_tunnels(appliance)
    """
    logger.debug(f"delete_multiple_tunnels(appliance={appliance})")
    
    url = RestURL.DELETEMULTIPLETUNNELS
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_tunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple tunnels in one shot.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_tunnels(appliance)
    """
    logger.debug(f"get_multiple_tunnels(appliance={appliance})")
    
    url = RestURL.GETMULTIPLETUNNELS
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_tunnels_state_one(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple tunnels state in one shot.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_tunnels_state_one(appliance)
    """
    logger.debug(f"get_multiple_tunnels_state_one(appliance={appliance})")
    
    url = RestURL.GETSTATEMULTIPLETUNNELS
    
    
    return appliancePostBySp(url, data, appliance)


def get_list_interface_addresses_which(
    appliance: dict,
) -> dict:
    """
    Get a list of interface IP addresses which can be used as passthrough tunnel source IP addresses on this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_interface_addresses_which(appliance)
    """
    logger.debug(f"get_list_interface_addresses_which(appliance={appliance})")
    
    url = RestURL.PASS_THROUGH_TUNNEL_SOURCE_ENDPOINTS
    
    return applianceGetBySp(url, appliance)


def get_find_tunnels_with_matching_aliases(
    appliance: dict,
) -> dict:
    """
    Find tunnels with matching aliases
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_find_tunnels_with_matching_aliases(appliance)
    """
    logger.debug(f"get_find_tunnels_with_matching_aliases(appliance={appliance})")
    
    url = RestURL.TUNNEL_ALIASES
    
    return applianceGetBySp(url, appliance)


def get_current_list_physical_tunnels(
    appliance: dict,
) -> dict:
    """
    Get the current list of physical tunnels
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_physical_tunnels(appliance)
    """
    logger.debug(f"get_current_list_physical_tunnels(appliance={appliance})")
    
    url = RestURL.TUNNELALLIDS
    
    return applianceGetBySp(url, appliance)


def get_list_interface_addresses_which_get(
    appliance: dict,
) -> dict:
    """
    Get a list of interface IP addresses which can be used as tunnel source IP addresses on this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_interface_addresses_which_get(appliance)
    """
    logger.debug(f"get_list_interface_addresses_which_get(appliance={appliance})")
    
    url = RestURL.TUN_SRC_END
    
    return applianceGetBySp(url, appliance)


def get_current_list_tunnels_and(
    appliance: dict,
) -> dict:
    """
    Get the current list of tunnels and their configuration fields only.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_tunnels_and(appliance)
    """
    logger.debug(f"get_current_list_tunnels_and(appliance={appliance})")
    
    url = RestURL.TUNNELS
    
    return applianceGetBySp(url, appliance)


def add_delete_and_modify_tunnels(
    appliance: dict,
    tunnel_name1: Dict[str, Any],
) -> dict:
    """
    Add/delete and modify tunnels.
    
    Args:
        appliance: Appliance dict object with session
        tunnel_name1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_delete_and_modify_tunnels(appliance, tunnel_name1={...})
    """
    logger.debug(f"add_delete_and_modify_tunnels(appliance={appliance})")
    
    url = RestURL.TUNNELS
    
    payload = {
        "tunnelName1": tunnel_name1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_tunnel_name(
    appliance: dict,
    id: str,
) -> dict:
    """
    Delete a tunnel by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_tunnel_name(appliance, id="value")
    """
    logger.debug(f"delete_tunnel_name(appliance={appliance}, id={id})")
    
    url = RestURL.TUNNELS_ID % (id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_specific_tunnel_name(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get a specific tunnel by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_tunnel_name(appliance, id="value")
    """
    logger.debug(f"get_specific_tunnel_name(appliance={appliance}, id={id})")
    
    url = RestURL.TUNNELS_ID % (id)
    
    return applianceGetBySp(url, appliance)


def modify_add_single_tunnel_name(
    appliance: dict,
    id: str,
    admin: str = "",
    auto_mtu: bool = False,
    ctrl_pkt: Optional[Dict[str, Any]] = None,
    destination: str = "",
    gre_proto: int = 0,
    ipsec: Optional[Dict[str, Any]] = None,
    ipsec_arc_window: str = "",
    ipsec_enable: bool = False,
    local_vrf: int = 0,
    max_bw: int = 0,
    max_bw_auto: bool = False,
    min_bw: int = 0,
    mode: str = "",
    mtu: int = 0,
    options: int = 0,
    pkt: Optional[Dict[str, Any]] = None,
    source: str = "",
    threshold: Optional[Dict[str, Any]] = None,
    type: str = "",
    udp_dest_port: int = 0,
    udp_flows: int = 0,
    peer_auth_modes: Optional[List[str]] = None,
    ppk_id: str = "",
    ppk_val: str = "",
    ppk_type: int = 0,
    ppk_mandatory: bool = False,
) -> dict:
    """
    Modify or add a single tunnel by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        admin: Admin state of the tunnel - takes two values: 'up' or 'down'.
        auto_mtu: Determines if the tunnel should have auto MTU detection.
        ctrl_pkt: No description
        destination: Destination IP address.
        gre_proto: GRE protocol in the GRE header
        ipsec: No description
        ipsec_arc_window: IPSec ARC Window - not configurable.
        ipsec_enable: A quick shortcut for knowing if tunnel mode is IPSec. You can get the same in...
        local_vrf: Routing segmentation segment ID
        max_bw: If the tunnel max bandwidth is manually configured, use this field and set ma...
        max_bw_auto: If the tunnel max bandwidth needs to be set to auto, this field must be true.
        min_bw: Tunnel minimum bandwidth
        mode: Tunnel mode: it can be one of 'gre', 'udp', 'ipsec'
        mtu: Tunnel MTU. If 'auto_mtu' is false, user must set a specific tunnel mtu value
        options: Not used. Do not send in POST message
        pkt: No description
        source: Source IP address of the tunnel.
        threshold: No description
        type: Not used. Do not send in POST message.
        udp_dest_port: If the tunnel is of type 'udp', the udp port to use.
        udp_flows: If tunnel mode is udp, this field determines how many different udp flows are...
        peer_auth_modes: Authentication modes. 0 - Pre Shared key, 1 - End Entity Certificate, 2 - PPK
        ppk_id: Post-quantum Pre-shared key Id. Mandatory when peerAuthModes is 2.
        ppk_val: Post-quantum Pre-shared key value. Mandatory when peerAuthModes is 2.
        ppk_type: Post-quantum Pre-shared key type. Mandatory when peerAuthModes is 2. 0-Ascii,...
        ppk_mandatory: Fallback case if the peer doesnt support PPK. 
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_add_single_tunnel_name(appliance, id="value")
    """
    logger.debug(f"modify_add_single_tunnel_name(appliance={appliance}, id={id})")
    
    url = RestURL.TUNNELS_ID % (id)
    
    payload = {
        "admin": admin,
        "auto_mtu": auto_mtu,
        "ctrl_pkt": ctrl_pkt,
        "destination": destination,
        "gre_proto": gre_proto,
        "ipsec": ipsec,
        "ipsec_arc_window": ipsec_arc_window,
        "ipsec_enable": ipsec_enable,
        "local_vrf": local_vrf,
        "max_bw": max_bw,
        "max_bw_auto": max_bw_auto,
        "min_bw": min_bw,
        "mode": mode,
        "mtu": mtu,
        "options": options,
        "pkt": pkt,
        "source": source,
        "threshold": threshold,
        "type": type,
        "udp_dest_port": udp_dest_port,
        "udp_flows": udp_flows,
        "peerAuthModes": peer_auth_modes,
        "ppk_id": ppk_id,
        "ppk_val": ppk_val,
        "ppk_type": ppk_type,
        "ppk_mandatory": ppk_mandatory,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_start_mtu_discovery_list_input(
    appliance: dict,
    tunnels: List[str],
) -> dict:
    """
    Start MTU discovery on the list of input tunnels.
    
    Args:
        appliance: Appliance dict object with session
        tunnels: tunnel IDs
    
    Returns:
        dict: API response
    
    Example:
        >>> add_start_mtu_discovery_list_input(appliance, tunnels={...})
    """
    logger.debug(f"add_start_mtu_discovery_list_input(appliance={appliance})")
    
    url = RestURL.TUNNELS_AUTO_DISCOVER_MTU
    
    payload = {
        "tunnels": tunnels,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_current_list_tunnels_and_get(
    appliance: dict,
) -> dict:
    """
    Get the current list of tunnels and their configuration as well as some state information like uptime and operational state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_tunnels_and_get(appliance)
    """
    logger.debug(f"get_current_list_tunnels_and_get(appliance={appliance})")
    
    url = RestURL.TUNNELS_CONFIG_AND_STATE
    
    return applianceGetBySp(url, appliance)


def set_ipsec_preshared_key_multiple(
    appliance: dict,
    tunnel_name1: Dict[str, Any],
) -> dict:
    """
    Set the ipsec preshared key for multiple tunnels.
    
    Args:
        appliance: Appliance dict object with session
        tunnel_name1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_ipsec_preshared_key_multiple(appliance, tunnel_name1={...})
    """
    logger.debug(f"set_ipsec_preshared_key_multiple(appliance={appliance})")
    
    url = RestURL.TUNNELS_IPSEC_KEY
    
    payload = {
        "tunnelName1": tunnel_name1,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_tunnel(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure tunnel with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_tunnel("<redacted-ip>", config)
    """
    logger.info(f"Configuring tunnel on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_tunnel is a template - customize for your use case")
    return {}
