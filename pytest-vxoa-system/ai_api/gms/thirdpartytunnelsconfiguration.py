"""
REST API functions for thirdpartytunnelsconfiguration

This module provides functions to interact with the Thirdpartytunnelsconfiguration REST API endpoints.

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


def add_batch_pass(nePk, tunnel_ids, cached=None):
    """
    Retrieve batch of pass-through tunnel configurations

    Endpoint: POST /tunnels/passThrough/state/getBatch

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
    url = GmsRestURL.GMS_TUNNEL_PT_TUNNELS_CONFIG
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
def get_batch_pass_state(nePk, tunnel_ids, cached=None):
    """
    Retrieve batch of pass-through tunnel states

    This endpoint retrieves the state of a batch of pass-through tunnels for the nePk.

    Endpoint: POST /tunnels/passThrough/state/getBatch

    Parameters:
        nePk (string, required): Appliance nePk
        tunnel_ids (list, required): List of tunnel IDs to retrieve tunnel states
        cached (string, optional): Get data from cache (true) or from appliance (false).

    Request Body Schema:
        Array of strings - tunnel IDs
        Example: ["tunnel1", "tunnel2", "tunnel3"]

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TUNNEL_PT_TUNNELS_STATE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, tunnel_ids)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_list_tunnels(state=None):
    """
    Get the current list of tunnels state

    Endpoint: POST /tunnels/thirdParty/state

    Parameters:
        state (string, optional): The state regular expression which is used to match a tunnel state

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TUNNELS_THIRDPARTY_STATE
    query_params = []
    if state is not None:
        query_params.append(f"state={state}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_search_pass(limit, nePk=None, tunnelId=None, matchingAlias=None, matchingService=None, state=None, id=None, alias=None, tag=None, srcNePk=None, destNePk=None, destTunnelId=None, destTunnelAlias=None, operStatus=None, adminStatus=None, remoteIdState=None, fecStatus=None, fecRatio=None):
    """
    Search pass through tunnels

    Endpoint: GET /tunnels2/passThrough

    Parameters:
        nePk (string, optional): The appliance's id/nePk
        tunnelId (string, optional): The ID of the pass through tunnel
        matchingAlias (string, optional): Search for all tunnels that have this string in it's alias
        matchingService (string, optional): Search for all tunnels that have this string in it's Peer/service
        limit (number, required): The max number of tunnels to return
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
    url = GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if tunnelId is not None:
        query_params.append(f"tunnelId={tunnelId}")
    if matchingAlias is not None:
        query_params.append(f"matchingAlias={matchingAlias}")
    if matchingService is not None:
        query_params.append(f"matchingService={matchingService}")
    if limit is not None:
        query_params.append(f"limit={limit}")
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
