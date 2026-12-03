"""
REST API functions for appliancecpustats

This module provides functions to interact with the Appliancecpustats REST API endpoints.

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


def add_cpu_history(nePk):
    """
    Retrieve CPU history data and upload to Orchestrator database

    Endpoint: POST /appliance/cpustat/historical/fetch

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_CPUSTAT_HISTORICAL_FETCH
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_cancel_cup(nePk):
    """
    Cancel CUP stats fetch request

    Endpoint: GET /appliance/cpustat/historical/cancelfetch

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_CPUSTAT_HISTORICAL_CANCELFETCH
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_cup_stats_fetch_request_status(nePk):
    """
    CUP stats fetch request status

    Endpoint: GET /appliance/cpustat/historical/isfetchinprogress

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_CPUSTAT_HISTORICAL_ISFETCHINPROGRESS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_max_timestamp(nePk):
    """
    Max Timestamp of CPU stats that are available on Orchestrator

    Endpoint: GET /appliance/cpustat/historical/maxtimestamp

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_CPUSTAT_HISTORICAL_MAXTIMESTAMP
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_appliance_cpu(nePk, cpuid):
    """
    Appliance CPU timeseries stats

    Endpoint: GET /stats/timeseries/cpustat

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        cpuid (string, required): CPU ID.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_CPUSTAT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cpuid is not None:
        query_params.append(f"cpuid={cpuid}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
