"""
REST API functions for bondedtunnelsconfiguration

This module provides functions to interact with the Bondedtunnelsconfiguration REST API endpoints.

Auto-generated from OpenAPI specification

-------------------------------------------------------------------------------------------------
RESPONSE SCHEMAS (from swagger_gms.txt)
-------------------------------------------------------------------------------------------------

1. NePkToBondedTunnelsMap:
   Structure: { nePk -> BondedTunnelsIdToTunnelMap }
   Used by: GET /tunnels2/bonded
   Example:
   {
       "1.NE": { tunnelId -> BondedTunnelConfig2 },
       "2.NE": { tunnelId -> BondedTunnelConfig2 }
   }

2. BondedTunnelsIdToTunnelMap:
   Structure: { tunnelId -> BondedTunnelConfig2 }
   Used by: GET /tunnels2/bondedTunnelsWithPhysicalTunnel
   Example:
   {
       "bondedTunnel_1": { BondedTunnelConfig2 },
       "bondedTunnel_2": { BondedTunnelConfig2 }
   }

3. BondedTunnelConfig2:
   Properties:
       - id (string): The id of the tunnel
       - alias (string): The alias/name used in UI
       - operStatus (string): Current status ("Up", "Down", etc.)
       - adminStatus (string): Admin status of the tunnel
       - srcNePk (string): Source appliance nePk
       - destNePk (string): Destination appliance nePk
       - destTunnelId (string): Opposite tunnel id
       - destTunnelAlias (string): Opposite tunnel alias
       - overlayId (number): The overlay Id for bonded tunnel
       - tag (string): The overlay name
       - gmsMarked (string): Whether Orchestrator added/modified this tunnel
       - children (array): Array of PhysicalTunnelConfig2 objects

4. TunnelState:
   Properties:
       - oper (string): Operational status
       - self (string): Tunnel name
       - auto_mtu (integer): Auto MTU detection
       - cur_max_bw (string): Current max bandwidth
       - cur_min_bw (string): Current min bandwidth
       - cur_mtu (string): Current MTU
       - cur_set_max_bw (string): Current set max bandwidth
       - uptime (integer): Tunnel uptime in milliseconds
       - remote_id (integer): Remote tunnel ID
       - encap (string): Encapsulation info
       - encap_brief (string): Brief encapsulation info
       - details (string): Detailed tunnel information
       - ipsec_health (string): IPSec health status
       - ipsec_sas (string): IPSec SAs
       - ipsec_stats (string): IPSec statistics
       - num_ipsec_sas (string): Number of IPSec SAs
       - config_bin (string): Binary config
       - state_bin (string): Binary state
       - qos_stats (string): QoS statistics
       - rem_sys_bw (string): Remote system bandwidth
       - quiescence (boolean): Quiescence state
       - refunk (boolean): Refunk state
       - ipsec_debug (string): IPSec debug info
       - pkt (object): KPTState object

5. TunnelConfigData:
   Properties:
       - admin (string): Admin state ("up" or "down")
       - auto_mtu (boolean): Auto MTU detection
       - ctrl_pkt (object): FecSettings for control packets
       - destination (string): Destination IP address
       - gre_proto (integer): GRE protocol in header
       - ipsec_arc_window (string): IPSec ARC window
       - ipsec_enable (boolean): IPSec enabled
       - max_bw (integer): Max bandwidth in Kbps
       - max_bw_auto (boolean): Auto max bandwidth
       - min_bw (integer): Minimum bandwidth
       - mode (string): Tunnel mode ("gre", "udp", "ipsec")
       - mtu (integer): Tunnel MTU
       - pkt (object): FecSettings for data packets
       - self (string): Tunnel name
       - source (string): Source IP address
       - threshold (object): TunnelHealthFailureCount
       - udp_dest_port (integer): UDP destination port
       - udp_flows (integer): Number of UDP flows

6. BondedTunnelConfigData:
   Extended version of TunnelConfigData with additional fields:
       - id2 (integer): Overlay id (1-7)
       - tag_name (string): Overlay name
       - bound_tun (object): BoundTunnels object

7. AllStates:
   Returned by POST /tunnels/bonded/state
   Contains tunnel state information across appliances

-------------------------------------------------------------------------------------------------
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


def add_batch_bonded(nePk, tunnel_ids, cached=None):
    """
    Retrieve batch of bonded tunnel states

    This endpoint retrieves the state of a batch of bonded tunnels for the nePk.

    Endpoint: POST /tunnels/bonded/state/getBatch

    Parameters:
        nePk (string, required): Appliance nePk
        tunnel_ids (list, required): List of tunnel IDs to retrieve tunnel states
                                     Example: ["bondedTunnel_139", "bondedTunnel_140"]
        cached (string, optional): Get data from cache (true) or from appliance (false).
                                  Default: "true"
                                  Allowed values: "true", "false"

    Request Body:
        List of tunnel IDs (array of strings)
        Example: ["bondedTunnel_139", "bondedTunnel_140"]

    Response Schema (Dict[tunnelId -> TunnelState]):
        {
            "<tunnelId>": {  // TunnelState
                "oper": "string",  // Operational status
                "self": "string",  // Tunnel name
                "auto_mtu": integer,
                "cur_max_bw": "string",
                "cur_min_bw": "string",
                "cur_mtu": "string",
                "cur_set_max_bw": "string",
                "uptime": integer,  // milliseconds
                "remote_id": integer,
                "encap": "string",
                "encap_brief": "string",
                "details": "string",
                "ipsec_health": "string",
                "ipsec_sas": "string",
                "ipsec_stats": "string",
                "num_ipsec_sas": "string",
                "config_bin": "string",
                "state_bin": "string",
                "qos_stats": "string",
                "rem_sys_bw": "string",
                "quiescence": boolean,
                "refunk": boolean,
                "ipsec_debug": "string",
                "pkt": {...}  // KPTState object
            }
        }

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> tunnel_ids = ["bondedTunnel_139", "bondedTunnel_140"]
        >>> tunnels = add_batch_bonded(nePk="1.NE", tunnel_ids=tunnel_ids, cached="true")
        >>> for tunnel_id, tunnel_state in tunnels.items():
        ...     print(f"Tunnel {tunnel_id}: {tunnel_state.get('oper')}")
    """
    url = GmsRestURL.TUNNELS_BONDED_STATE_GETBATCH
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    # Request body should be an array of tunnel IDs
    request_body = tunnel_ids if tunnel_ids else []
    
    response = postGmsRestSession(url, request_body)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_list_tunnels(appliance_ids=None):
    """
    Get the current list of tunnels state

    The returned data is a tunnels configuration object, it contains tunnel names like: 
    default, passthrough and passthrough-unshaped.

    Endpoint: POST /tunnels/bonded/state

    Parameters:
        appliance_ids (list, optional): List of appliance IDs (nePk) to get tunnel states for.
                                       If not provided, returns tunnels for all appliances.

    Response Schema (AllStates):
        Returns tunnel state information for bonded tunnels.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_list_tunnels()  # Get all tunnel states
        >>> add_list_tunnels(appliance_ids=["1.NE", "2.NE"])  # Get states for specific appliances
    """
    url = GmsRestURL.TUNNELS_BONDED_STATE
    request_body = {}
    if appliance_ids is not None:
        request_body = {"nePks": appliance_ids}
    
    response = postGmsRestSession(url, request_body)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_bonded_tunnels(limit, nePk=None, tunnelId=None, matchingAlias=None, overlayId=None, state=None, id=None, alias=None, tag=None, srcNePk=None, destNePk=None, destTunnelId=None, destTunnelAlias=None, operStatus=None, adminStatus=None, remoteIdState=None, fecStatus=None, fecRatio=None, children=None):
    """
    Get bonded tunnels for all appliances

    NOTE: You should use the limit query parameter to limit the bonded tunnels returned. 
    There could be a lot of bonded tunnels in the network.
    The results are returned in an object/map of nePk -> <tunnelId, tunnel> from 
    Orchestrator cache and not from appliances.

    Endpoint: GET /tunnels2/bonded

    Parameters:
        nePk (string, optional): The appliance's id/nePk
        tunnelId (string, optional): The appliance's id/nePk
        limit (number, required): The max number of tunnels to return
        matchingAlias (string, optional): Search for all tunnels that have this string in it's alias
        overlayId (number, optional): Only return bonded tunnels that belong to this overlayId.
        state (string, optional): The regular expression to match a tunnel state
        id (boolean, optional): The bonded tunnel id
        alias (boolean, optional): The alias, this is the name of the tunnel used in the user interface
        tag (boolean, optional): The overlay name for the bonded tunnel
        srcNePk (boolean, optional): The nePk of the appliance that this bonded tunnel belongs to
        destNePk (boolean, optional): The nePk of the destination appliance for this tunnel
        destTunnelId (boolean, optional): The tunnel id of the opposite tunnel on the destination appliance
        destTunnelAlias (boolean, optional): The tunnel alias of the opposite tunnel on the destination appliance
        operStatus (boolean, optional): The current status of the tunnel
        adminStatus (boolean, optional): The admin status of the tunnel
        remoteIdState (boolean, optional): Remote tunnel id state
        fecStatus (boolean, optional): The FEC status of the tunnel
        fecRatio (boolean, optional): The FEC ratio
        children (boolean, optional): Physical Tunnels for bonded tunnel

    Response Schema (NePkToBondedTunnelsMap):
        {
            "<nePk>": {  // Appliance nePk
                "<tunnelId>": {  // BondedTunnelConfig2
                    "id": "string",
                    "alias": "string",
                    "operStatus": "string",  // e.g., "Up", "Down"
                    "adminStatus": "string",
                    "srcNePk": "string",
                    "destNePk": "string",
                    "destTunnelId": "string",
                    "destTunnelAlias": "string",
                    "overlayId": number,
                    "tag": "string",  // overlay name
                    "gmsMarked": "string",
                    "children": [...]  // PhysicalTunnelConfig2 array
                }
            }
        }

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS2_BONDED
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if tunnelId is not None:
        query_params.append(f"tunnelId={tunnelId}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if matchingAlias is not None:
        query_params.append(f"matchingAlias={matchingAlias}")
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if state is not None:
        query_params.append(f"state={state}")
    if id is not None:
        query_params.append(f"id={id}")
    if alias is not None:
        query_params.append(f"alias={alias}")
    if tag is not None:
        query_params.append(f"tag={tag}")
    if srcNePk is not None:
        query_params.append(f"srcNePk={srcNePk}")
    if destNePk is not None:
        query_params.append(f"destNePk={destNePk}")
    if destTunnelId is not None:
        query_params.append(f"destTunnelId={destTunnelId}")
    if destTunnelAlias is not None:
        query_params.append(f"destTunnelAlias={destTunnelAlias}")
    if operStatus is not None:
        query_params.append(f"operStatus={operStatus}")
    if adminStatus is not None:
        query_params.append(f"adminStatus={adminStatus}")
    if remoteIdState is not None:
        query_params.append(f"remoteIdState={remoteIdState}")
    if fecStatus is not None:
        query_params.append(f"fecStatus={fecStatus}")
    if fecRatio is not None:
        query_params.append(f"fecRatio={fecRatio}")
    if children is not None:
        query_params.append(f"children={children}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_bonded_tunnels(nePk, physicalTunnelId, state=None):
    """
    Get bonded tunnels a physical tunnel belongs to

    You can use this API to get all the bonded tunnels that have this physical tunnel bonded. 
    Data is get from cache.

    Endpoint: GET /tunnels2/bondedTunnelsWithPhysicalTunnel

    Parameters:
        nePk (string, required): The appliance's id/nePk
        physicalTunnelId (string, required): A physical tunnel ID, all bonded tunnels that have this tunnel as a child tunnel will be returned
        state (string, optional): The regular expression to match a tunnel state

    Response Schema (BondedTunnelsIdToTunnelMap):
        {
            "<tunnelId>": {  // BondedTunnelConfig2
                "id": "string",
                "alias": "string",
                "operStatus": "string",  // e.g., "Up", "Down"
                "adminStatus": "string",
                "srcNePk": "string",
                "destNePk": "string",
                "destTunnelId": "string",
                "destTunnelAlias": "string",
                "overlayId": number,
                "tag": "string",  // overlay name
                "gmsMarked": "string",
                "children": [...]  // PhysicalTunnelConfig2 array
            }
        }

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS2_BONDEDTUNNELSWITHPHYSICALTUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if physicalTunnelId is not None:
        query_params.append(f"physicalTunnelId={physicalTunnelId}")
    if state is not None:
        query_params.append(f"state={state}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response


def verify_physical_tunnels_status(tunnel_response, expected_count=None, expected_status="Up - Active", nePk_ids=None):
    """
    Verify physical tunnels count and status from get_all_bonded_tunnels() response
    
    This helper function:
    - Extracts physical tunnel names from children section
    - Checks operStatus of each physical tunnel
    - Counts total tunnels and tunnels matching expected status
    - Can filter by specific appliance IDs (nePks)
    
    Args:
        tunnel_response (dict): Response from get_all_bonded_tunnels()
        expected_count (int, optional): Expected number of physical tunnels
        expected_status (str): Expected operStatus (default: "Up - Active")
        nePk_ids (list, optional): List of appliance nePks to verify tunnels for.
                                   If None, verifies tunnels for all appliances.
                                   Example: ["1.NE", "2.NE"]
    
    Returns:
        dict: {
            'total_physical_tunnels': int,
            'matching_status_count': int,
            'physical_tunnels': list of dicts with tunnel details,
            'verification_passed': bool,
            'appliances_checked': list of nePks that were checked
        }
    
    Example:
        >>> # Verify tunnels for all appliances
        >>> response = get_all_bonded_tunnels(limit=1000, overlayId=123)
        >>> result = verify_physical_tunnels_status(response, expected_count=4)
        >>> 
        >>> # Verify tunnels for specific appliances only
        >>> result = verify_physical_tunnels_status(response, expected_count=2, nePk_ids=["1.NE"])
        >>> if result['verification_passed']:
        ...     print(f"All {result['total_physical_tunnels']} tunnels are {expected_status}")
    """
    physical_tunnels = []
    total_count = 0
    matching_status_count = 0
    appliances_checked = []
    
    if not tunnel_response or not isinstance(tunnel_response, dict):
        return {
            'total_physical_tunnels': 0,
            'matching_status_count': 0,
            'physical_tunnels': [],
            'verification_passed': False,
            'appliances_checked': []
        }
    
    # Convert nePk_ids to set for faster lookup if provided
    nePk_filter = set(nePk_ids) if nePk_ids else None
    
    # Iterate through each appliance (nePk)
    for ne_pk, bonded_tunnels_map in tunnel_response.items():
        # Skip this appliance if nePk_ids filter is provided and this nePk is not in the list
        if nePk_filter and ne_pk not in nePk_filter:
            continue
        
        appliances_checked.append(ne_pk)
        if not isinstance(bonded_tunnels_map, dict):
            continue
            
        # Iterate through each bonded tunnel
        for bonded_tunnel_id, bonded_tunnel_info in bonded_tunnels_map.items():
            if not isinstance(bonded_tunnel_info, dict):
                continue
            
            # Get children (physical tunnels) array
            children = bonded_tunnel_info.get('children', [])
            if not isinstance(children, list):
                continue
            
            # Process each physical tunnel in children
            for physical_tunnel in children:
                if not isinstance(physical_tunnel, dict):
                    continue
                
                total_count += 1
                
                # Extract physical tunnel details
                tunnel_alias = physical_tunnel.get('alias', 'unknown')
                tunnel_id = physical_tunnel.get('id', 'unknown')
                oper_status = physical_tunnel.get('operStatus', 'unknown')
                src_ne_pk = physical_tunnel.get('srcNePk', ne_pk)
                dest_ne_pk = physical_tunnel.get('destNePk', 'unknown')
                dest_tunnel_alias = physical_tunnel.get('destTunnelAlias', 'unknown')
                
                # Check if status matches expected
                status_matches = (oper_status == expected_status)
                if status_matches:
                    matching_status_count += 1
                
                # Store tunnel details
                physical_tunnels.append({
                    'alias': tunnel_alias,
                    'id': tunnel_id,
                    'operStatus': oper_status,
                    'srcNePk': src_ne_pk,
                    'destNePk': dest_ne_pk,
                    'destTunnelAlias': dest_tunnel_alias,
                    'bondedTunnelId': bonded_tunnel_id,
                    'statusMatches': status_matches
                })
    
    # Determine if verification passed
    verification_passed = True
    if expected_count is not None:
        verification_passed = (total_count == expected_count)
    
    verification_passed = verification_passed and (matching_status_count == total_count)
    
    return {
        'total_physical_tunnels': total_count,
        'matching_status_count': matching_status_count,
        'physical_tunnels': physical_tunnels,
        'verification_passed': verification_passed,
        'expected_status': expected_status,
        'appliances_checked': appliances_checked
    }


