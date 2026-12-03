"""
REST API functions for statsdebug

This module provides functions to interact with the Statsdebug REST API endpoints.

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


def get_httpport():
    """
    Get HttpPort

    Endpoint: GET /stats/infrastructure/httpPort

    Expected Response Codes:
        200: The HTTP Port where orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_HTTPPORT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hostname():
    """
    Get HostName

    Endpoint: GET /stats/infrastructure/hostName

    Expected Response Codes:
        200: The HostName where orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_HOSTNAME
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ipaddress():
    """
    Get IpAddress

    Endpoint: GET /stats/infrastructure/ipAddress

    Expected Response Codes:
        200: The IpAddress where orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_IPADDRESS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_platforminfo():
    """
    Get PlatformInfo

    Endpoint: GET /stats/infrastructure/platformInfo

    Expected Response Codes:
        200: The PlatformInfo where orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_PLATFORMINFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_validates_configure():
    """
    Validates Configure Logging

    Endpoint: GET /stats/infrastructure/validateConfigureLogger

    Expected Response Codes:
        200: Validates the logging behavior for both on prem and cloud container

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_VALIDATECONFIGURELOGGERC
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_validates_container():
    """
    Validates container

    Endpoint: GET /stats/infrastructure/isInContainer

    Expected Response Codes:
        200: Validates Container mode or not

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_ISINCONTAINER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_osflavorversion():
    """
    Get OsFlavorVersion

    Endpoint: GET /stats/infrastructure/osFlavorVersion

    Expected Response Codes:
        200: The OsFlavorVersion where orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_OSFLAVORVERSION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchmodel_config():
    """
    Get OrchModel config data

    Endpoint: GET /stats/infrastructure/orchestratorModel

    Expected Response Codes:
        200: The OrchestratorModel where Orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_ORCHESTRATORMODEL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_buildindatacreater_user():
    """
    Get BuildInDataCreater User info

    Endpoint: GET /stats/infrastructure/buildInUserDetails

    Expected Response Codes:
        200: The BuildInUserDetails where Orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_BUILDINUSERDETAILS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_smtp_config():
    """
    Get Smtp config upgrader resourceKey List

    Endpoint: GET /stats/infrastructure/smtpConfiguration

    Expected Response Codes:
        200: The SmtpConfiguration where Orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_SMTPCONFIGURATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hourlyflowstatsretention():
    """
    Get HourlyFlowStatsRetention 

    Endpoint: GET /stats/infrastructure/hourlyFlowStatsRetention

    Expected Response Codes:
        200: The hourlyFlowStats where Orchestrator is deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_HOURLYFLOWSTATSRETENTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_checks_if_certificate_is_present_in_config_status():
    """
    checks if Certificate is Present in config

    Endpoint: GET /stats/infrastructure/isCertificatePresent

    Expected Response Codes:
        200: Checks certificate is present or not

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_ISCERTIFICATEPRESENT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_enviroment_variables():
    """
    fetch From Enviroment Variables 

    Endpoint: GET /stats/infrastructure/dBEnvVariables

    Expected Response Codes:
        200: Returns dBEnvVariables information

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_INFRASTRUCTURE_DBENVVARIABLES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_particular_action_using_guid_key_status():
    """
    Get status of a particular action using guid key

    Certain actions like appliance upgrade, appliance restore etc., return a key as in response. Check for status of such operations using the key

    Endpoint: GET /statsCollector/dataStatus

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_DATASTATUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_statisticsp99_entries(nePk):
    """
    Get all StatisticsP99 entries

    Endpoint: GET /stats/orchestrationTask/stats/appliance

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_ORCHESTRATIONTASK_STATS_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
