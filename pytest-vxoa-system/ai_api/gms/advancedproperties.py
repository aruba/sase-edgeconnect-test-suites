"""
REST API functions for advancedproperties

This module provides functions to interact with the Advancedproperties REST API endpoints.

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


def get_orchestrator_advanced():
    """
    Get Orchestrator advanced properties

    Endpoint: GET /gms/advancedProperties

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ADVANCED_PROPERTIES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_orchestrator_advanced(ContentSecurityPolicyHeaderEnabled=None, MultipleOrchestratorsForOneZscalerAccount=None, bondedTunnelReorderWaitTime=None, bridgeCacheExpireTime=None, dbPoolConnectionTimeout=None, dbPoolIdleTimeout=None, dbPoolLeakDetectionThreshold=None, dbPoolMaxConnectionLifeTime=None, dbPoolMaxConnections=None, dbPoolMinimumIdleConnections=None, dbPoolValidationTimeout=None, denyApplianceOnDelete=None, emailImagesMaxSize=None, excludeTables=None, excludedTableNames=None, failedLoginAttemptThreshold=None, fileOpsChunkSize=None, jettyAcceptQueueSize=None, jettyIdleTimeout=None, mgmtInterface=None, modifyTunnelBatchSize=None, newSoftwareReleasesNotification=None, oauthRefreshTokenRefreshTime=None, restRequestStatsCollection=None, restRequestTimeout=None, sslExcludeCiphers=None, sslExcludeProtocols=None, sslIncludeCiphers=None, sslIncludeProtocols=None, cc_enable=None, user_passwordMinLen=None, user_passwordFailedThreshold=None, resetTimerForFailedLoginAttempts_mins=None, sshClientCiphers=None, hpesseIPSECprimaryHostname=None, hpesseIPSECsecondaryHostname=None):
    """
    Update Orchestrator advanced properties

    Endpoint: PUT /gms/advancedProperties

    Parameters:
        ContentSecurityPolicyHeaderEnabled (boolean, optional): Default value is true 
        MultipleOrchestratorsForOneZscalerAccount (boolean, optional): Default value is false 
        bondedTunnelReorderWaitTime (integer, optional): Default value is 100 
        bridgeCacheExpireTime (integer, optional): Default value is 120 
        dbPoolConnectionTimeout (integer, optional): Default value is 30000 
        dbPoolIdleTimeout (integer, optional): Default value is 120000 
        dbPoolLeakDetectionThreshold (integer, optional): Default value is 300000 
        dbPoolMaxConnectionLifeTime (integer, optional): Default value is 300000
        dbPoolMaxConnections (integer, optional): Default value is 1000 
        dbPoolMinimumIdleConnections (integer, optional): Default value is 10 
        dbPoolValidationTimeout (integer, optional): Default value is 3000 
        denyApplianceOnDelete (boolean, optional): Default value is true 
        emailImagesMaxSize (integer, optional): Default value is 10 
        excludeTables (boolean, optional): Default value is false 
        excludedTableNames (string, optional): Default value is 'dailyapp,dailydrc,dailydrops,dailydscp,dailyflow,dailyinterface,dailyjitter,dailymemory,dailynxtraffic,dailyshaper,dailytrafficclass,dailytunneltraffic,hourlyapp,hourlydns,hourlydrc,hourlydrops,hourlydscp,hourlyflow,hourlyflowapp,hourlyflowapp2,hourlyinterface,hourlyjitter,hourlylatency,hourlyloss,hourlynxtraffic,hourlyport,hourlyshaper,hourlytoptalkers,hourlytrafficclass,hourlytunneltraffic,minuteapp,minutedrc,minutedrops,minutedscp,minuteflow,minuteinterface,minutejitter,minutenxtraffic,minuteshaper,minutetrafficclass,minutetunneltraffic,neconfig2,hourlyBehavioral,minuteinterfaceoverlay,hourlyinterfaceoverlay,dailyinterfaceoverlay,restrequesttimestats,minutemos,hourlymos,dailymos,minuteboost,hourlyboost,dailyboost,minutesecuritypolicy,hourlysecuritypolicy,dailysecuritypolicy' 
        failedLoginAttemptThreshold (integer, optional): Default value is 5 
        fileOpsChunkSize (integer, optional): Default value is 1024 * 1024 
        jettyAcceptQueueSize (integer, optional): Default value is 1000 
        jettyIdleTimeout (integer, optional): Default value is 60000 
        mgmtInterface (string, optional): Default value is 'eth0' 
        modifyTunnelBatchSize (integer, optional): Default value is 500 
        newSoftwareReleasesNotification (boolean, optional): Default value is true 
        oauthRefreshTokenRefreshTime (integer, optional): time interval in minutes to periodically check whether refresh token is still valid for OAuth sessions
        restRequestStatsCollection (boolean, optional): Default value is true 
        restRequestTimeout (integer, optional): Default value is 60 
        sslExcludeCiphers (string, optional): Default value is '.*NULL.*,.*RC4.*,.*MD5.*,.*DES.*,.*DSS.*' 
        sslExcludeProtocols (string, optional): Default value is 'SSL,SSLv3,SSLv2,SSLv2Hello,TLSv1,TLSv1.1' 
        sslIncludeCiphers (string, optional): Default value is 'TLS_DHE_RSA.*,TLS_ECDHE.*' 
        sslIncludeProtocols (string, optional): Default value is 'TLSv1.2' 
        cc_enable (boolean, optional): Default value is false. Used to enable/disable Common Critieria condition. 
        user_passwordMinLen (integer, optional): Default value is 8. Defines the maximum of password minimum characters.
        user_passwordFailedThreshold (integer, optional): Default value is 4. Defines the number of times wrong passwords can be entered.
        resetTimerForFailedLoginAttempts_mins (integer, optional): Reset interval for wrong login, specified in minutes
        sshClientCiphers (string, optional): List of client ciphers that are used for sftp, ssh, scp
        hpesseIPSECprimaryHostname (string, optional): Primary FQDN for HPE SSE. Default value is ipsec-proxy-geo.axisapps.io
        hpesseIPSECsecondaryHostname (string, optional): Secondary FQDN for HPE SSE. Default value is ipsec-proxy-secondary-geo.axisapps.io

    Returns:
        Response data and status code
    """
    url = GmsRestURL.ADVANCED_PROPERTIES
    data = {}
    if ContentSecurityPolicyHeaderEnabled is not None:
        data["ContentSecurityPolicyHeaderEnabled"] = ContentSecurityPolicyHeaderEnabled
    if MultipleOrchestratorsForOneZscalerAccount is not None:
        data["MultipleOrchestratorsForOneZscalerAccount"] = MultipleOrchestratorsForOneZscalerAccount
    if bondedTunnelReorderWaitTime is not None:
        data["bondedTunnelReorderWaitTime"] = bondedTunnelReorderWaitTime
    if bridgeCacheExpireTime is not None:
        data["bridgeCacheExpireTime"] = bridgeCacheExpireTime
    if dbPoolConnectionTimeout is not None:
        data["dbPoolConnectionTimeout"] = dbPoolConnectionTimeout
    if dbPoolIdleTimeout is not None:
        data["dbPoolIdleTimeout"] = dbPoolIdleTimeout
    if dbPoolLeakDetectionThreshold is not None:
        data["dbPoolLeakDetectionThreshold"] = dbPoolLeakDetectionThreshold
    if dbPoolMaxConnectionLifeTime is not None:
        data["dbPoolMaxConnectionLifeTime"] = dbPoolMaxConnectionLifeTime
    if dbPoolMaxConnections is not None:
        data["dbPoolMaxConnections"] = dbPoolMaxConnections
    if dbPoolMinimumIdleConnections is not None:
        data["dbPoolMinimumIdleConnections"] = dbPoolMinimumIdleConnections
    if dbPoolValidationTimeout is not None:
        data["dbPoolValidationTimeout"] = dbPoolValidationTimeout
    if denyApplianceOnDelete is not None:
        data["denyApplianceOnDelete"] = denyApplianceOnDelete
    if emailImagesMaxSize is not None:
        data["emailImagesMaxSize"] = emailImagesMaxSize
    if excludeTables is not None:
        data["excludeTables"] = excludeTables
    if excludedTableNames is not None:
        data["excludedTableNames"] = excludedTableNames
    if failedLoginAttemptThreshold is not None:
        data["failedLoginAttemptThreshold"] = failedLoginAttemptThreshold
    if fileOpsChunkSize is not None:
        data["fileOpsChunkSize"] = fileOpsChunkSize
    if jettyAcceptQueueSize is not None:
        data["jettyAcceptQueueSize"] = jettyAcceptQueueSize
    if jettyIdleTimeout is not None:
        data["jettyIdleTimeout"] = jettyIdleTimeout
    if mgmtInterface is not None:
        data["mgmtInterface"] = mgmtInterface
    if modifyTunnelBatchSize is not None:
        data["modifyTunnelBatchSize"] = modifyTunnelBatchSize
    if newSoftwareReleasesNotification is not None:
        data["newSoftwareReleasesNotification"] = newSoftwareReleasesNotification
    if oauthRefreshTokenRefreshTime is not None:
        data["oauthRefreshTokenRefreshTime"] = oauthRefreshTokenRefreshTime
    if restRequestStatsCollection is not None:
        data["restRequestStatsCollection"] = restRequestStatsCollection
    if restRequestTimeout is not None:
        data["restRequestTimeout"] = restRequestTimeout
    if sslExcludeCiphers is not None:
        data["sslExcludeCiphers"] = sslExcludeCiphers
    if sslExcludeProtocols is not None:
        data["sslExcludeProtocols"] = sslExcludeProtocols
    if sslIncludeCiphers is not None:
        data["sslIncludeCiphers"] = sslIncludeCiphers
    if sslIncludeProtocols is not None:
        data["sslIncludeProtocols"] = sslIncludeProtocols
    if cc_enable is not None:
        data["cc.enable"] = cc_enable
    if user_passwordMinLen is not None:
        data["user.passwordMinLen"] = user_passwordMinLen
    if user_passwordFailedThreshold is not None:
        data["user.passwordFailedThreshold"] = user_passwordFailedThreshold
    if resetTimerForFailedLoginAttempts_mins is not None:
        data["resetTimerForFailedLoginAttempts(mins)"] = resetTimerForFailedLoginAttempts_mins
    if sshClientCiphers is not None:
        data["sshClientCiphers"] = sshClientCiphers
    if hpesseIPSECprimaryHostname is not None:
        data["hpesseIPSECprimaryHostname"] = hpesseIPSECprimaryHostname
    if hpesseIPSECsecondaryHostname is not None:
        data["hpesseIPSECsecondaryHostname"] = hpesseIPSECsecondaryHostname

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_orchestrator_metadata():
    """
    Get Orchestrator metadata of the advanced properties

    Endpoint: GET /gms/advancedProperties/metadata

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_ADVANCEDPROPERTIES_METADATA
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

