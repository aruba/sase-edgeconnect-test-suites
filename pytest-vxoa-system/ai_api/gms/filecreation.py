"""
REST API functions for filecreation

This module provides functions to interact with the Filecreation REST API endpoints.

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


def add_api_used(type, qqfile, file_data):
    """
    This API is to be used with fineuploader.js plugin. See fineuploader.com

    Endpoint: POST /fileCreation/fineUploader

    Parameters:
        type (string, required): Type of upload
        qqfile (string, required): Name of the file
        file_data (bytes, required): Binary file data for multipart upload

    Example:
        with open('file.bin', 'rb') as f:
            data = f.read()
        add_api_used('image', 'file.bin', data)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.FILECREATION_FINEUPLOADER
    query_params = []
    if type is not None:
        query_params.append(f"type={type}")
    if qqfile is not None:
        query_params.append(f"qqfile={qqfile}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, file_data)
    
    # Validate response
    return response
