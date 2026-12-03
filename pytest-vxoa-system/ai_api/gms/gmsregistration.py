"""
REST API functions for gmsregistration

This module provides functions to interact with the Gmsregistration REST API endpoints.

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


def gets_setting():
    """
    Gets setting for GMS registration on appliance

    Please use /gms/gmsRegistration2

    Endpoint: GET /gms/gmsRegistration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_GMSREGISTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_setting_gms(customDefaultIP, label=None):
    """
    update setting for GMS registration on appliance

    Endpoint: POST /gms/gmsRegistration2

    Parameters:
        customDefaultIP (string, required): The user set default domain or IP to send to appliances
        label (object, optional): list of labels

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_GMSREGISTRATION
    data = {}
    if customDefaultIP is not None:
        data["customDefaultIP"] = customDefaultIP
    if label is not None:
        data["label"] = label

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def gets_setting(nePk=None):
    """
    Gets setting for GMS registration on appliance

    This configuration determines what appliances will use to connect to Orchestrator. If the customDefaultIP is a blank string, Orchestrator will send it's internal management IP (returned as internalManagementIP) as the default.<br /> <br /> If any labels are configured, it will push that IP/domain instead.

    Endpoint: GET /gms/gmsRegistration2

    Parameters:
        nePk (string, optional): The appliance nePk.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_GMSREGISTRATION2
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_setting_gms(customDefaultIP, label=None):
    """
    update setting for GMS registration on appliance

    Configure what IP or domain is sent to appliances (to connect to Orchestrator). If the customDefaultIP is set to blank, Orchestrator will send it's internal management IP to the appliances. Otherwise, the default will be the customDefaultIP. <br /><br /> Under 'label' you can also specify which IP or domain to send if the appliance is using the label in it's deployment configuration. <br /><br /> If Orchestrator is managed by Orchestrator SP, the customDefaultIP cannot be empty

    Endpoint: POST /gms/gmsRegistration2

    Parameters:
        customDefaultIP (string, required): The user set default domain or IP to send to appliances
        label (object, optional): list of labels

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_GMSREGISTRATION2
    data = {}
    if customDefaultIP is not None:
        data["customDefaultIP"] = customDefaultIP
    if label is not None:
        data["label"] = label

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response

