"""
REST API functions for linkintegrity

This module provides functions to interact with the Linkintegrity REST API endpoints.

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


def add_operation_start(DSCP, duration, testProgram, testMode, nePks=None, nePkA=None, nePkB=None, customParameters=None):
    """
    POST operation to start link integrity test between two appliances.

    Endpoint: POST /linkIntegrityTest/run

    Parameters:
        nePks (array, optional): The nePks of the appliances
        DSCP (string, required): DSCP setup for link integrity test. If you don't want to specify a DSCP value, put 'any'.
        nePkA (object, optional)
        nePkB (object, optional)
        duration (string, required): Duration of the run for each side. Unit is second.
        testProgram (string, required): Test program desired for link integrity test. Currently we support 'iperf' and 'tcpperf'.
        customParameters (string, optional): Additional custom params for 'tcpperf' program.
        testMode (string, required): Test mode for link integrity test. Supported modes are 'loss' and 'throughput'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LINKINTIGRITYTEST_RUN
    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if DSCP is not None:
        data["DSCP"] = DSCP
    if nePkA is not None:
        data["nePkA"] = nePkA
    if nePkB is not None:
        data["nePkB"] = nePkB
    if duration is not None:
        data["duration"] = duration
    if testProgram is not None:
        data["testProgram"] = testProgram
    if customParameters is not None:
        data["customParameters"] = customParameters
    if testMode is not None:
        data["testMode"] = testMode

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_operation_to_retrieve_current_link_integrity_test_for_desired_appliance_status(nePk):
    """
    Operation to retrieve current link integrity test status for desired appliance.

    Endpoint: GET /linkIntegrityTest/status

    Parameters:
        nePk (string, required): Internal ID of the appliance from which you want to retrieve status information.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LINKINTIGRITYTEST_STATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
