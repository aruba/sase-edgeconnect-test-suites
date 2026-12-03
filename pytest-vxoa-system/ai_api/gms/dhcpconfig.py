"""
REST API functions for dhcpconfig

This module provides functions to interact with the Dhcpconfig REST API endpoints.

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


def get_orchestrator_dhcp():
    """
    Get orchestrator DHCP settings

    These setting are used to manage a global DHCP pool on the orchestrator. Also they serve as defaults for the DHCP settings in the Deployment Profiles

    Endpoint: GET /dhcpConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_save_orchestrator(dhcpFoSetting=None, mode=None, relayConfig=None, serverConfig=None):
    """
    Save orchestrator DHCP settings

    Endpoint: POST /dhcpConfig

    Parameters:
        dhcpFoSetting (object, optional): List of dhcp failover settings configured on the interfaces
        mode (string, optional): Default DHCP mode setting per appliance interface, options are ['server', 'relay', 'none')
        relayConfig (object, optional): DHCP relay global settings
        serverConfig (object, optional): DHCP server global settings

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG
    data = {}
    if dhcpFoSetting is not None:
        data["dhcpFoSetting"] = dhcpFoSetting
    if mode is not None:
        data["mode"] = mode
    if relayConfig is not None:
        data["relayConfig"] = relayConfig
    if serverConfig is not None:
        data["serverConfig"] = serverConfig

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_dhcp_leases(nePk, cached, maxLease):
    """
    Get DHCP leases information.

    Endpoint: GET /dhcpConfig/leases

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)
        maxLease (integer, required): Limit the number of leases retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_LEASES_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if maxLease is not None:
        query_params.append(f"maxLease={maxLease}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_list_reserved():
    """
    Get list of reserved subnets from the DHCP pool

    Endpoint: GET /dhcpConfig/reservations

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESERVATIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_reserve_subnet(nePk=None, ifName=None, mask=None, serialNum=None, startIp=None):
    """
    Reserve a subnet in the DHCP pool

    Endpoint: POST /dhcpConfig/reservations

    Parameters:
        nePk (string, optional): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        ifName (string, optional): LAN side interface name on appliance, for eg: lan0
        mask (number, optional): Mask value of DHCP pool reservation
        serialNum (string, optional): Serial number to match on
        startIp (string, optional): Start IP address for DHCP pool reservation

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESERVATIONS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if ifName is not None:
        data["ifName"] = ifName
    if mask is not None:
        data["mask"] = mask
    if serialNum is not None:
        data["serialNum"] = serialNum
    if startIp is not None:
        data["startIp"] = startIp

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def update_dhcp_pool():
    """
    Update DHCP pool reservations list. This api can be used to clear up local reservations (that have not been configured on appliance yet)

    Endpoint: POST /dhcpConfig/reservations/gms

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESERVATIONS_GMS
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_dhcp_pool():
    """
    Remove all DHCP pool reservations

    Endpoint: POST /dhcpConfig/reset

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESET
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_dhcpd_leases(nePk, cached):
    """
    Get dhcpd leases report of failover state

    Endpoint: GET /dhcpConfig/state/failover

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_STATE_FAILOVER_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_dhcpd_service_status(nePk, cached):
    """
    Get dhcpd service status

    Endpoint: GET /dhcpConfig/service

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_SERVICE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_dhcpd_profiler(nePk, cached):
    """
    Get dhcpd Profiler

    Endpoint: GET /dhcpConfig/profiler

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_PROFILERC
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_dhcp_profiler(nePk, ipHelper1=None, ipHelper2=None):
    """
    DHCP profiler post configurations

    Endpoint: POST /dhcpConfig/profiler

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        ipHelper1 (object, optional)
        ipHelper2 (object, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_PROFILERC
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if ipHelper1 is not None:
        data["ipHelper1"] = ipHelper1
    if ipHelper2 is not None:
        data["ipHelper2"] = ipHelper2

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_dhcp_scope(nePk):
    """
    Get dhcp scope utilization threshold

    Endpoint: GET /dhcpConfig/utilizationThreshold

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_UTILIZATIONTHRESHOLD
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_dhcp_scope(nePk, scopeUtilizationThreshold=None):
    """
    DHCP scope utilization threshold post configurations

    Endpoint: POST /dhcpConfig/utilizationThreshold

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        scopeUtilizationThreshold (integer, optional): Scope utilization threshold. range 61-99

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_UTILIZATIONTHRESHOLD
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if scopeUtilizationThreshold is not None:
        data["scopeUtilizationThreshold"] = scopeUtilizationThreshold

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_dhcpd_addresspool(nePk, cached):
    """
    Get dhcpd Addresspool

    Endpoint: GET /dhcpConfig/remoteSubnets

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_REMOTESUBNETS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_dhcp_addresspool(nePk, isEdit=None, gatewayIp=None, scopeName=None, ipRange=None, defaultLeaseTime=None, dnsServers=None, maxLeaseTime=None, netBiosNodeType=None, netBiosServers=None, ntpServers=None):
    """
    DHCP addresspool post configurations

    Endpoint: POST /dhcpConfig/remoteSubnets

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        isEdit (boolean, optional): is edit
        gatewayIp (string, optional): Gateway ip
        scopeName (string, optional): scope name of the address pool
        ipRange (array, optional)
        defaultLeaseTime (number, optional): In seconds
        dnsServers (array, optional)
        maxLeaseTime (number, optional): In seconds
        netBiosNodeType (string, optional): Enum with options ['B', 'P', 'M', 'H']. Defaults to 'H'
        netBiosServers (array, optional)
        ntpServers (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_REMOTESUBNETS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if isEdit is not None:
        data["isEdit"] = isEdit
    if gatewayIp is not None:
        data["gatewayIp"] = gatewayIp
    if scopeName is not None:
        data["scopeName"] = scopeName
    if ipRange is not None:
        data["ipRange"] = ipRange
    if defaultLeaseTime is not None:
        data["defaultLeaseTime"] = defaultLeaseTime
    if dnsServers is not None:
        data["dnsServers"] = dnsServers
    if maxLeaseTime is not None:
        data["maxLeaseTime"] = maxLeaseTime
    if netBiosNodeType is not None:
        data["netBiosNodeType"] = netBiosNodeType
    if netBiosServers is not None:
        data["netBiosServers"] = netBiosServers
    if ntpServers is not None:
        data["ntpServers"] = ntpServers

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_dhcpd_scope(nePk, cached):
    """
    Get dhcpd scope

    Endpoint: GET /dhcpConfig/scope

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_SCOPE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_dhcpd_reservation(nePk, cached):
    """
    Get dhcpd reservation

    Endpoint: GET /dhcpConfig/reservation

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESERVATION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_dhcp_reservation(nePk, deviceName=None, ip=None, mac=None):
    """
    DHCP reservation post configurations

    Endpoint: POST /dhcpConfig/reservation

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        deviceName (string, optional): Name of device
        ip (string, optional): IP address
        mac (string, optional): MAC address

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RESERVATION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if deviceName is not None:
        data["deviceName"] = deviceName
    if ip is not None:
        data["ip"] = ip
    if mac is not None:
        data["mac"] = mac

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_dhcpd_relay(nePk, cached):
    """
    Get dhcpd relay

    Endpoint: GET /dhcpConfig/relay

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_RELAY
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_dhcpd_settings(nePk, cached):
    """
    Get dhcpd settings

    Endpoint: GET /dhcpConfig/dhcpSettings

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_DHCPSETTINGS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_dhcp_settings(nePk, mode=None, server=None, relay=None):
    """
    DHCP settings post configurations

    Endpoint: POST /dhcpConfig/dhcpSettings

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        mode (string, optional): mode of dhcp related lan interface
        server (object, optional)
        relay (object, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DHCPCONFIG_DHCPSETTINGS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if mode is not None:
        data["mode"] = mode
    if server is not None:
        data["server"] = server
    if relay is not None:
        data["relay"] = relay

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def create_dhcp_addresspool_simple(subnet_with_mask, isEdit=None, gatewayIp=None, scopeName=None, ipRange=None, defaultLeaseTime=None, dnsServers=None, maxLeaseTime=None, netBiosNodeType=None, netBiosServers=None, ntpServers=None):
    """
    Convenience wrapper for add_dhcp_addresspool with individual parameters
    
    Constructs the proper subnet_with_mask structure and calls add_dhcp_addresspool.
    Uses schema: dhcpdAddresspoolpostProps
    
    Parameters:
        subnet_with_mask (str, required): Key for the dhcpdAddresspoolpostProps entry
        isEdit (bool, optional): is edit
        gatewayIp (str, optional): Gateway ip
        scopeName (str, optional): scope name of the address pool
        ipRange (list, optional): 
        defaultLeaseTime (float, optional): In seconds
        dnsServers (list, optional): 
        maxLeaseTime (float, optional): In seconds
        netBiosNodeType (str, optional): Enum with options ['B', 'P', 'M', 'H']. Defaults to 'H'
        netBiosServers (list, optional): 
        ntpServers (list, optional): 
    
    Returns:
        Response data and status code
    
    Example:
        create_dhcp_addresspool_simple("subnet_with_mask_value", True, "gatewayIp_value", "scopeName_value")
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if isEdit is not None:
        entry_data["isEdit"] = isEdit
    if gatewayIp is not None:
        entry_data["gatewayIp"] = gatewayIp
    if scopeName is not None:
        entry_data["scopeName"] = scopeName
    if ipRange is not None:
        entry_data["ipRange"] = ipRange
    if defaultLeaseTime is not None:
        entry_data["defaultLeaseTime"] = defaultLeaseTime
    if dnsServers is not None:
        entry_data["dnsServers"] = dnsServers
    if maxLeaseTime is not None:
        entry_data["maxLeaseTime"] = maxLeaseTime
    if netBiosNodeType is not None:
        entry_data["netBiosNodeType"] = netBiosNodeType
    if netBiosServers is not None:
        entry_data["netBiosServers"] = netBiosServers
    if ntpServers is not None:
        entry_data["ntpServers"] = ntpServers

    # Construct the map with the key
    data_map = {subnet_with_mask: entry_data}

    return add_dhcp_addresspool(data_map)


def modify_dhcp_settings_simple(interface_name, mode=None, server=None, relay=None):
    """
    Convenience wrapper for update_dhcp_settings with individual parameters
    
    Constructs the proper interface_name structure and calls update_dhcp_settings.
    Uses schema: dhcpdSettingsProps
    
    Parameters:
        interface_name (str, required): Key for the dhcpdSettingsProps entry
        mode (str, optional): mode of dhcp related lan interface
        server (str, optional):  (Schema: dhcpdAddresspool)
        relay (str, optional):  (Schema: dhcpdSettingsRelay)
    
    Returns:
        Response data and status code
    
    Example:
        modify_dhcp_settings_simple("interface_name_value", "mode_value", "server_value", "relay_value")
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if mode is not None:
        entry_data["mode"] = mode
    if server is not None:
        entry_data["server"] = server
    if relay is not None:
        entry_data["relay"] = relay

    # Construct the map with the key
    data_map = {interface_name: entry_data}

    return update_dhcp_settings(data_map)
