"""
REST API functions for livetaillogger

This module provides functions to interact with the Livetaillogger REST API endpoints.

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


def get_all_feature_specified(feature=None):
    """
    If feature is specified, returns an array of logger names related to a specific feature  in the Orchestrator. Else, returns all logger names in the current log4j configuration.

    Endpoint: GET /liveTailLogger/getLoggers

    Parameters:
        feature (string, optional): feature whose loggers we would like to get

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LIVETAILLOGGER_GETLOGGERS
    query_params = []
    if feature is not None:
        query_params.append(f"feature={feature}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
