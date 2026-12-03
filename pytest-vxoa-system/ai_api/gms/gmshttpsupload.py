"""
REST API functions for gmshttpsupload

This module provides functions to interact with the Gmshttpsupload REST API endpoints.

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


def add_upload_intermediate(certificateData, keyData, intermediateCertFileContent=None):
    """
    upload the intermediate certs, certificate and key files

    Endpoint: POST /gms/httpsCertificate

    Parameters:
        certificateData (string, required)
        intermediateCertFileContent (string, optional)
        keyData (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_HTTPSCERTIFICATE
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if intermediateCertFileContent is not None:
        data["intermediateCertFileContent"] = intermediateCertFileContent
    if keyData is not None:
        data["keyData"] = keyData

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_validate_certificate(certificateData, keyData, intermediateCertFileContent=None):
    """
    Validate the certificate and key

    Endpoint: POST /gms/httpsCertificate/validation

    Parameters:
        certificateData (string, required)
        intermediateCertFileContent (string, optional)
        keyData (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_HTTPSCERTIFICATE_VALIDATION
    data = {}
    if certificateData is not None:
        data["certificateData"] = certificateData
    if intermediateCertFileContent is not None:
        data["intermediateCertFileContent"] = intermediateCertFileContent
    if keyData is not None:
        data["keyData"] = keyData

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
