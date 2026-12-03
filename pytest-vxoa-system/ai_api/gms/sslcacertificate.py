"""
REST API functions for sslcacertificate

This module provides functions to interact with the Sslcacertificate REST API endpoints.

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


def add_api_will(certificateData, isPFX=None, password=None):
    """
    This API will take certificate date and return certificate information in text

    Endpoint: POST /sslCertificate/getText

    Parameters:
        certificateData (string, required)
        isPFX (boolean, optional)
        password (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLCACERTIFICATE_GETTEXT
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if isPFX is not None:
        data["isPFX"] = isPFX
    if password is not None:
        data["password"] = password

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_validate_ssl(certificateData, isSslCACert, isPFX=None, passPhrase=None, password=None):
    """
    Validate the SSL CA certificate file.

    Endpoint: POST /sslCACertificate/validation

    Parameters:
        certificateData (string, required)
        isPFX (boolean, optional)
        isSslCACert (boolean, required)
        passPhrase (string, optional)
        password (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLCACERTIFICATE_VALIDATION
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if isPFX is not None:
        data["isPFX"] = isPFX
    if isSslCACert is not None:
        data["isSslCACert"] = isSslCACert
    if passPhrase is not None:
        data["passPhrase"] = passPhrase
    if password is not None:
        data["password"] = password

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_ca_ssl(nePk, cached):
    """
    Get all CA SSL certificates on the appliance.

    Endpoint: GET /sslCACertificate

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLCACERTIFICATE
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
def add_api_will(isPFX, isSslCACert, certificateData=None, keyData=None, passPhrase=None, password=None):
    """
    This API will take certificate date and return certificate information

    Endpoint: POST /sslCertificate/getInfo

    Parameters:
        certificateData (string, optional): 
        isPFX (boolean, required): 
        isSslCACert (boolean, required): 
        keyData (string, optional): 
        passPhrase (string, optional): 
        password (string, optional): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLCERTIFICATE_GETINFO
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if isPFX is not None:
        data["isPFX"] = isPFX
    if isSslCACert is not None:
        data["isSslCACert"] = isSslCACert
    if keyData is not None:
        data["keyData"] = keyData
    if passPhrase is not None:
        data["passPhrase"] = passPhrase
    if password is not None:
        data["password"] = password

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_api_will(certificateData, isPFX=None, password=None):
    """
    This API will take certificate date and return certificate information in text

    Endpoint: POST /sslCertificate/getText

    Parameters:
        certificateData (string, required): 
        isPFX (boolean, optional): 
        password (string, optional): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLCERTIFICATE_GETTEXT
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if isPFX is not None:
        data["isPFX"] = isPFX
    if password is not None:
        data["password"] = password

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response

