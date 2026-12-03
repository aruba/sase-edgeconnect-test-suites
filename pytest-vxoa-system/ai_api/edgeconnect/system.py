"""
System REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: system

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_system_level: Get appliance's system level configuration data.
    - set_appliance_system_level: Set appliance's system level configuration.
    - get_specific_system_attribute: Get a specific system configuration attribute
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


def get_appliance_system_level(
    appliance: dict,
) -> dict:
    """
    Get appliance's system level configuration data.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_system_level(appliance)
    """
    logger.debug(f"get_appliance_system_level(appliance={appliance})")
    
    url = RestURL.SYSTEM
    
    return applianceGetBySp(url, appliance)


def set_appliance_system_level(
    appliance: dict,
    auto_ipid: bool = False,
    auto_pol_lookup_intvl: int = 0,
    auto_subnet: Optional[Dict[str, Any]] = None,
    auto_syn: bool = False,
    auto_tunnel: bool = False,
    bridge_loop_test: bool = False,
    bw: Optional[Dict[str, Any]] = None,
    disk_encrypt_enable: bool = False,
    dpc: Optional[Dict[str, Any]] = None,
    excess_flow: Optional[Dict[str, Any]] = None,
    ha_if: str = "",
    idrc: Optional[Dict[str, Any]] = None,
    igmp_snooping: bool = False,
    int_hairpin: bool = False,
    ipsec_override: bool = False,
    max_tcp_mss: int = 0,
    nat: bool = False,
    network_role: int = 0,
    nm_fsp_enable: bool = False,
    nm_media: int = 0,
    nm_mode: int = 0,
    node_dns: Optional[Dict[str, Any]] = None,
    options: int = 0,
    orch_guid: str = "",
    passthru_to_sender: bool = False,
    port_fwd_rules: str = "",
    quies_tun_ka_intvl: int = 0,
    server_mode: Optional[Dict[str, Any]] = None,
    shaperinbound: Optional[Dict[str, Any]] = None,
    smb_signing: bool = False,
    tcp_inact_time: int = 0,
    tun_alarms: Optional[Dict[str, Any]] = None,
    udp_inact_time: int = 0,
    udp_ipsec_lcl_ports: str = "",
    udp_ipsec_peer_ports: str = "",
    sfw_snat_exceptions: str = "",
) -> dict:
    """
    Set appliance's system level configuration.
    
    Args:
        appliance: Appliance dict object with session
        auto_ipid: Enable auto IP ID
        auto_pol_lookup_intvl: Auto policy lookup interval
        auto_subnet: No description
        auto_syn: Enable auto SYN
        auto_tunnel: Enable auto tunnel
        bridge_loop_test: Bridge loop test
        bw: No description
        disk_encrypt_enable: Enable disk encryption
        dpc: No description
        excess_flow: No description
        ha_if: High availability interface
        idrc: No description
        igmp_snooping: Bridge multicast IGMP snooping
        int_hairpin: Enable internal hairpinning
        ipsec_override: SSL IPSec override
        max_tcp_mss: Maximum TCP MSS range from 500 to 9000
        nat: Enable NAT
        network_role: Network role
        nm_fsp_enable: Enable network memory FSP
        nm_media: System network memory media
        nm_mode: System network memory mode
        node_dns: No description
        options: Tunnel system level options for future
        orch_guid: Orchestrator GUID
        passthru_to_sender: Disable passthrough L2 return to sender
        port_fwd_rules: Inbound port forwarding rules
        quies_tun_ka_intvl: Quiescent-tunnel keep alive time range from 1 to 65535
        server_mode: No description
        shaperinbound: No description
        smb_signing: SMB signing optimization
        tcp_inact_time: Non-accelerated TCP Flow Timeout in seconds range from 1 to 65535
        tun_alarms: No description
        udp_inact_time: UDP flow timeout in seconds range from 1 to 65535
        udp_ipsec_lcl_ports: List of ports used locally for UDP IPSec tunnels
        udp_ipsec_peer_ports: List of ports used by peers for UDP IPSec tunnels
        sfw_snat_exceptions: The address group of which the IP addresses are not translated under stateful...
    
    Returns:
        dict: API response
    
    Example:
        >>> set_appliance_system_level(appliance, auto_ipid=True)
    """
    logger.debug(f"set_appliance_system_level(appliance={appliance})")
    
    url = RestURL.SYSTEM
    
    payload = {
        "auto_ipid": auto_ipid,
        "auto_pol_lookup_intvl": auto_pol_lookup_intvl,
        "auto_subnet": auto_subnet,
        "auto_syn": auto_syn,
        "auto_tunnel": auto_tunnel,
        "bridge_loop_test": bridge_loop_test,
        "bw": bw,
        "disk_encrypt_enable": disk_encrypt_enable,
        "dpc": dpc,
        "excess_flow": excess_flow,
        "ha_if": ha_if,
        "idrc": idrc,
        "igmp_snooping": igmp_snooping,
        "int_hairpin": int_hairpin,
        "ipsec_override": ipsec_override,
        "max_tcp_mss": max_tcp_mss,
        "nat": nat,
        "network_role": network_role,
        "nm_fsp_enable": nm_fsp_enable,
        "nm_media": nm_media,
        "nm_mode": nm_mode,
        "node_dns": node_dns,
        "options": options,
        "orch_guid": orch_guid,
        "passthru_to_sender": passthru_to_sender,
        "port_fwd_rules": port_fwd_rules,
        "quies_tun_ka_intvl": quies_tun_ka_intvl,
        "serverMode": server_mode,
        "shaperinbound": shaperinbound,
        "smb_signing": smb_signing,
        "tcp_inact_time": tcp_inact_time,
        "tun_alarms": tun_alarms,
        "udp_inact_time": udp_inact_time,
        "udp_ipsec_lcl_ports": udp_ipsec_lcl_ports,
        "udp_ipsec_peer_ports": udp_ipsec_peer_ports,
        "sfw_snat_exceptions": sfw_snat_exceptions,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_specific_system_attribute(
    appliance: dict,
    attribute: str,
) -> dict:
    """
    Get a specific system configuration attribute
    
    Args:
        appliance: Appliance dict object with session
        attribute: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_system_attribute(appliance, attribute="value")
    """
    logger.debug(f"get_specific_system_attribute(appliance={appliance}, attribute={attribute})")
    
    url = RestURL.SYSTEM_ATTRIBUTE % (attribute)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_system(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure system with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_system("<redacted-ip>", config)
    """
    logger.info(f"Configuring system on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_system is a template - customize for your use case")
    return {}

