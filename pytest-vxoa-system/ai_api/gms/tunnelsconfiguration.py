"""
REST API functions for tunnelsconfiguration

This module provides functions to interact with the Tunnelsconfiguration REST API endpoints.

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


def add_batch_physical(nePk, tunnel_ids, cached=None):
    """
    Retrieve batch of physical tunnel configurations

    Endpoint: POST /tunnels/physical/config/getBatch

    Parameters:
        nePk (string, required): Appliance nePk
        tunnel_ids (list, required): List of tunnel IDs to retrieve tunnel configurations
        cached (string, optional): Get data from cache (true) or from appliance (false).

    Request Body Schema:
        Array of strings - tunnel IDs
        Example: ["tunnel1", "tunnel2", "tunnel3"]

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TUNNEL_UNDERLAY_TUNNELS_CONFIG
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, tunnel_ids)
    
    # Validate response
    return response
def get_batch_physical_state(nePk, tunnel_ids, cached=None):
    """
    Retrieve batch of physical tunnel states

    Endpoint: POST /tunnels/physical/state/getBatch

    Parameters:
        nePk (string, required): Appliance nePk
        tunnel_ids (list, required): List of tunnel IDs to retrieve tunnel states
        cached (string, optional): Get data from cache (true) or from appliance (false).

    Request Body Schema:
        Array of strings - tunnel IDs
        Example: ["tunnel1", "tunnel2", "tunnel3"]

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS_PHYSICAL_STATE_GETBATCH
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, tunnel_ids)
    
    # Validate response
    return response
def add_list_tunnels(state=None):
    """
    Get the current list of tunnels state

    Endpoint: POST /tunnels/physical/state

    Parameters:
        state (string, optional): The state regular expression which is used to match a tunnel state

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS_POST
    query_params = []
    if state is not None:
        query_params.append(f"state={state}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_initiate_traceroute(id, nePks=None):
    """
    Initiate a traceroute on a tunnel

    Endpoint: POST /tunnels/physical/traceroute

    Parameters:
        id (string, required): tunnel id
        nePks (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS_PHYSICAL_TRACEROUTE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_traceroute_state(id, nePks=None):
    """
    Get traceroute state for a tunnel

    Endpoint: POST /tunnels/physical/tracerouteState

    Parameters:
        id (string, required): tunnel id
        nePks (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS_PHYSICAL_TRACEROUTESTATE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_tunnel_id(nePk, state=None):
    """
    Get tunnel id's of physical tunnels of an appliance with particular state

    Endpoint: GET /tunnels/physical/tunnelIds

    Parameters:
        nePk (string, required): The nePk of the appliance
        state (string, optional): The state of the tunnel to search. It could be states like Up, Down, etc.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TUNNEL_UNDERLAY_TUNNELS_IDS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if state is not None:
        query_params.append(f"state={state}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_search_total(metaData):
    """
    Search total tunnel count, all appliances

    Endpoint: GET /tunnels2

    Parameters:
        metaData (boolean, required): Sub-resource type

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS
    query_params = []
    if metaData is not None:
        query_params.append(f"metaData={metaData}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_tunnels_between(limit, matchingAlias=None, overlayId=None, state=None, nePks=None):
    """
    Get all tunnels between appliances

    Endpoint: POST /tunnels2/getTunnelsBetweenAppliances

    Parameters:
        limit (number, required): The max number of tunnels to return
        matchingAlias (string, optional): Match the tunnel's alias on a text string
        overlayId (string, optional): The overlay ID to match tunnels on. 0 would be all physical tunnels, all - would be all bonded tunnels
        state (string, optional): The regular expression to match a tunnel state
        nePks (array, optional): An array of appliance ids in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GET_TUNNELS
    query_params = []
    if limit is not None:
        query_params.append(f"limit={limit}")
    if matchingAlias is not None:
        query_params.append(f"matchingAlias={matchingAlias}")
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if state is not None:
        query_params.append(f"state={state}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_search_physical(limit, nePk=None, tunnelId=None, matchingAlias=None, state=None, id=None, alias=None, tag=None, srcNePk=None, destNePk=None, destTunnelId=None, destTunnelAlias=None, operStatus=None, adminStatus=None, remoteIdState=None, fecStatus=None, fecRatio=None):
    """
    Search physical tunnels, all appliances

    Endpoint: GET /tunnels2/physical

    Parameters:
        nePk (string, optional): The appliance's id/nePk
        tunnelId (string, optional): The ID of the pass through tunnel
        limit (number, required): The max number of tunnels to return
        matchingAlias (string, optional): Match the tunnel's alias on a text string
        state (string, optional): The regular expression to match a tunnel state
        id (boolean, optional): The bonded tunnel id
        alias (boolean, optional): he alias, this is the name of the tunnel used in the user interface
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

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_PHYSICAL_TUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if tunnelId is not None:
        query_params.append(f"tunnelId={tunnelId}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if matchingAlias is not None:
        query_params.append(f"matchingAlias={matchingAlias}")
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
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_individual_tunnel(nePks=None):
    """
    Returns individual tunnel count by overlay on selected appliances

    Endpoint: POST /tunnels2/tunnelCounts

    Parameters:
        nePks (array, optional): An array of appliance ids in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS
    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
