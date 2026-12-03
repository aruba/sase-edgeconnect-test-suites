"""
REST API functions for sslsubstitutecert

This module provides functions to interact with the Sslsubstitutecert REST API endpoints.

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


def add_validate_ssl(certificateData, isPFX, isSslCACert, passPhrase=None, password=None):
    """
    Validate the SSL Substitute certificate

    Endpoint: POST /sslSubstituteCertificate/validation

    Parameters:
        certificateData (string, required): Certificate data
        isPFX (boolean, required): To specify whether certificate containing the private key or not
        isSslCACert (boolean, required)
        passPhrase (string, optional): Passphrase for the certificate
        password (string, optional): Password for the certificate

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLSUBSTITUTECERTIFICATE_VALIDATION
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
def get_all_ssl_substitute(nePk, cached):
    """
    Get all SSL Substitute certificates on the appliance.

    Endpoint: GET /sslSubstituteCertificate

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SSLSUBSTITUTECERTIFICATE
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
