"""
REST API functions for gmsstatscollection

This module provides functions to interact with the Gmsstatscollection REST API endpoints.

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


def is_statsCollection_enabled():
    """
    Gets stats collection enable/disable details

    Endpoint: GET /gms/statsCollection

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_COLLECTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_statsCollection_enable(Application=None, Dns=None, Drc=None, Drops=None, Dscp=None, Flow=None, Interface=None, Jitter=None, Port=None, Shaper=None, TopTalkers=None, Tunnel=None):
    """
    Used to enable/disable stats collection by orchestrator

    Endpoint: POST /gms/statsCollection

    Parameters:
        Application (boolean, optional): 
        Dns (boolean, optional): 
        Drc (boolean, optional): 
        Drops (boolean, optional): 
        Dscp (boolean, optional): 
        Flow (boolean, optional): 
        Interface (boolean, optional): 
        Jitter (boolean, optional): 
        Port (boolean, optional): 
        Shaper (boolean, optional): 
        TopTalkers (boolean, optional): 
        Tunnel (boolean, optional): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_COLLECTION
    data = {}
    if Application is not None:
        data["Application"] = Application
    if Dns is not None:
        data["Dns"] = Dns
    if Drc is not None:
        data["Drc"] = Drc
    if Drops is not None:
        data["Drops"] = Drops
    if Dscp is not None:
        data["Dscp"] = Dscp
    if Flow is not None:
        data["Flow"] = Flow
    if Interface is not None:
        data["Interface"] = Interface
    if Jitter is not None:
        data["Jitter"] = Jitter
    if Port is not None:
        data["Port"] = Port
    if Shaper is not None:
        data["Shaper"] = Shaper
    if TopTalkers is not None:
        data["TopTalkers"] = TopTalkers
    if Tunnel is not None:
        data["Tunnel"] = Tunnel

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_default():
    """
    To get default values for stats collection

    Endpoint: GET /gms/statsCollection/default

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATSCOLLECTION_DEFAULT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

