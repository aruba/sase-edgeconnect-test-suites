"""
REST API functions for thirdpartyservices

This module provides functions to interact with the Thirdpartyservices REST API endpoints.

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


def get_hpe_anw():
    """
    Get HPE ANW Central Site and appliances mapping

    Endpoint: GET /thirdPartyServices/arubaCentral/sitesMapping

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_manually_assign(nePk, origin=None, siteId=None, applianceName=None):
    """
    Manually assign appliance to the HPE ANW Central Site

    Endpoint: POST /thirdPartyServices/arubaCentral/sitesMapping

    Parameters:
        nePk (string, required): appliance nePk
        origin (string, optional): original site
        siteId (string, optional): new site id
        applianceName (string, optional): appliance host name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if origin is not None:
        data["origin"] = origin
    if siteId is not None:
        data["siteId"] = siteId
    if applianceName is not None:
        data["applianceName"] = applianceName

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_subscription():
    """
    Delete Subscription

    This will delete all HPE Aruba Networking central configuration including site to appliance association

    Endpoint: DELETE /thirdPartyServices/arubaCentral/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION_DELETE
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hpe_anw():
    """
    Returns HPE ANW Central subscription

    Endpoint: GET /thirdPartyServices/arubaCentral/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION_DELETE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(nePk, labelId, pop1, pop2):
    """
    Add/Update Subscription

    Endpoint: POST /thirdPartyServices/netskope/popOverride

    Parameters:
        nePk (string, required): appliance id
        labelId (string, required): Interface label ID
        pop1 (string, required): Primary IPv4 address or FQDN domain
        pop2 (string, required): Secondary IPv4 address or FQDN domain

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION_DELETE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if pop1 is not None:
        data["pop1"] = pop1
    if pop2 is not None:
        data["pop2"] = pop2

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_list_artifacts():
    """
    Returns list of artifacts for AWS Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/awsArtifacts

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_ARTIFACTS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_appliance():
    """
    Returns list of appliance artifacts for AWS Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/awsApplianceArtifactConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_aws_appliance(appliance, applianceStr, awsRegion, awsRegionStr, awsRtbId, awsRtbName, awsVpcId, awsVpcName, id, ruleName):
    """
    Set AWS appliance artifact config.

    Endpoint: POST /thirdPartyServices/awstgnm/awsApplianceArtifactConfig

    Parameters:
        appliance (array, required): AWS TGNM Appliance Configurations
        applianceStr (string, required): AWS TGNM Appliance selection
        awsRegion (string, required): AWS TGNM Region
        awsRegionStr (string, required): AWS TGNM Region selection
        awsRtbId (string, required): AWS TGNM Rtb ID
        awsRtbName (string, required): AWS TGNM Rtb Name
        awsVpcId (string, required): AWS VPC ID
        awsVpcName (string, required): AWS VPC Name
        id (string, required): AWS TGNM ID
        ruleName (string, required): AWS Rule Name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG
    data = {}
    if appliance is not None:
        data["appliance"] = appliance
    if applianceStr is not None:
        data["applianceStr"] = applianceStr
    if awsRegion is not None:
        data["awsRegion"] = awsRegion
    if awsRegionStr is not None:
        data["awsRegionStr"] = awsRegionStr
    if awsRtbId is not None:
        data["awsRtbId"] = awsRtbId
    if awsRtbName is not None:
        data["awsRtbName"] = awsRtbName
    if awsVpcId is not None:
        data["awsVpcId"] = awsVpcId
    if awsVpcName is not None:
        data["awsVpcName"] = awsVpcName
    if id is not None:
        data["id"] = id
    if ruleName is not None:
        data["ruleName"] = ruleName

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_list_aws():
    """
    Returns list of AWS VPN Connections created for appliances associated to Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/awsconfigurations

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWSCONFIGURATIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_segments():
    """
    Returns list of Segments in AWS Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/awsSegments

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_SEGMENTS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gets_all_aws_vpn_connection_bgp_peer_appliance_status(nePk, interfaceLabel=None, tgwId=None):
    """
    Gets all AWS VPN Connection BGP Peer Status of appliance

    Endpoint: GET /thirdPartyServices/awstgnm/connectionStatus

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        interfaceLabel (string, optional): interfaceLabel id will retrieve the BGP Peer status for a particular VPN Connection.
        tgwId (string, optional): tgwId will retrieve the BGP Peer status for a particular VPN Connection.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_CONNECTION_STATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if interfaceLabel is not None:
        query_params.append(f"interfaceLabel={interfaceLabel}")
    if tgwId is not None:
        query_params.append(f"tgwId={tgwId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_returns_aws_transit_gateway_network_manager_connectivity_status():
    """
    Returns AWS Transit Gateway Network Manager connectivity status

    The possible results are: 0 - Not Connected, 1 - Connected.

    Endpoint: GET /thirdPartyServices/awstgnm/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_core_networks():
    """
    Returns core networks With CN-Edges for AWS Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/coreNetworksWithCNEdges

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_CORENETWORKSWITHCNEDGES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_recommended_tunnel():
    """
    Returns recommended tunnel setting for AWS Transit Gateway Network Manager

    Endpoint: GET /thirdPartyServices/awstgnm/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_map_global():
    """
    Returns map of global network ID to Cne association list of AWS Transit Gateway objects available in orchestrator cache

    Endpoint: GET /thirdPartyServices/awstgnm/globalNetworkToCneAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_GLOBALNETWORKTOCNEASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_map_global():
    """
    Returns map of Global Network ID to list of AWS Transit Gateway Objects available in Orchestrator cache

    Endpoint: GET /thirdPartyServices/awstgnm/globalNetworkToTransitGatewayAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_GLOBAL_NET_TGW_ASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_aws():
    """
    Returns Appliance to AWS Transit Gateway Association

    Endpoint: GET /thirdPartyServices/awstgnm/globalNetworkToTransitGatewayAssociation/refresh

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_GLOBALNETWORKTOTRANSITGATEWAYASSOCIATION_REFRESH
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_map_global():
    """
    Returns map of Global Network ID to Global Network Name

    Endpoint: GET /thirdPartyServices/awstgnm/globalNetworksInfo

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_GLOBALNETWORKSINFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_primary_backup(serviceId):
    """
    Get primary and backup interface label order configured using which Vpn Connections will be created in AWS Transit Gateway Network Manager.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/interfaces

    Parameters:
        serviceId (integer, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_INTERFACES
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_primary_backup(0=None, 1=None):
    """
    Set primary and backup interface label order configured using which Vpn Connections will be created in AWS Transit Gateway Network Manager.

    Endpoint: POST /thirdPartyServices/awstgnm/interfaces

    Parameters:
        0 (array, optional): List of Primary Interfaces configured for AWS Transit Gateway Network Manager Orchestration.
        1 (array, optional): List of Backup Interfaces configured for AWS Transit Gateway Network Manager Orchestration.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_INTERFACES
    data = {}
    if 0 is not None:
        data["0"] = 0
    if 1 is not None:
        data["1"] = 1

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_aws_transit():
    """
    Returns AWS Transit Gateway Network Manager Orchestration Pause state

    Endpoint: GET /thirdPartyServices/awstgnm/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_PAUSE_ORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_aws_transit(paused):
    """
    Set AWS Transit Gateway Network Manager pause orchestration configuration.

    Endpoint: POST /thirdPartyServices/awstgnm/pauseOrchestration

    Parameters:
        paused (boolean, required): True means paused, false means resumed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_AWS_PAUSE_ORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_polling_interval():
    """
    Return polling interval in seconds to get the latest Global Network and associated Transit Gateways from AWS Portal

    By default this value is 600 (10 minutes)

    Endpoint: GET /thirdPartyServices/awstgnm/pollingInterval

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_POLLINGINTERVAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_aws_transit(deletionType=None):
    """
    Delete AWS Transit Gateway Network Manager Subscription

    Endpoint: DELETE /thirdPartyServices/awstgnm/subscription

    Parameters:
        deletionType (string, optional): deletionType value can be one of deleteSubscription or forceDeleteSubscription

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION
    query_params = []
    if deletionType is not None:
        query_params.append(f"deletionType={deletionType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_aws_transit():
    """
    Returns AWS Transit Gateway Network Manager subscription

    Endpoint: GET /thirdPartyServices/awstgnm/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(awsAccessKeyId, awsSecretAccessKey):
    """
    Add/Update AWS Transit Gateway Network Manager Subscription

    Endpoint: POST /thirdPartyServices/awstgnm/subscription

    Parameters:
        awsAccessKeyId (string, required): The access key id used to login
        awsSecretAccessKey (string, required): The access secret key used to login

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION
    data = {}
    if awsAccessKeyId is not None:
        data["awsAccessKeyId"] = awsAccessKeyId
    if awsSecretAccessKey is not None:
        data["awsSecretAccessKey"] = awsSecretAccessKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_aws():
    """
    Returns Appliance to AWS TransitGateway Association

    Endpoint: GET /thirdPartyServices/awstgnm/tgwAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance(enabled=None):
    """
    Posts Appliance to AWS Transit Gateway association

    Endpoint: POST /thirdPartyServices/netskope/applianceAssociation

    Parameters:
        enabled (array, optional): An array of appliance IDs (nePks) of appliances associated to the Netskope.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ASSOCIATION
    data = {}
    if enabled is not None:
        data["enabled"] = enabled

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_aws_transit():
    """
    Returns AWS Transit Gateway association ID to name.

    Endpoint: GET /thirdPartyServices/awstgnm/tgwIdToName

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGW_ID_TO_NAME
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_not():
    """
    Returns appliance not in AWS Transit Gateway network.

    Endpoint: GET /thirdPartyServices/awstgnm/tgwNotInGlobalNetwork

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TGWNOTINGLOBALNETWORKI
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_tunnel_settings(serviceId):
    """
    Get tunnel settings configured to build AWS VPN Connection tunnels.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/tunnelSetting

    Parameters:
        serviceId (integer, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TUNNEL_SETTING
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_tunnel_settings(serviceId, admin, authenticationAlgorithm, autoMaxBandwidthEnabled, dhgroup, dpdDelay, dpdRetry, encryptionAlgorithm, exchangeMode, ikeAuthenticationAlgorithm, ikeEncryptionAlgorithm, ikeLifetime, ikeVersion, ipsecAntiReplayWindow, lifebytes, lifetime, mode, pfs, pfsgroup, idStr=None, idType=None, presharedKey=None):
    """
    Set tunnel settings configured to build AWS VPN Connection tunnels.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/tunnelSetting

    Parameters:
        serviceId (integer, required): Service ID
        admin (string, required): admin status
        authenticationAlgorithm (string, required): IPsec authentication algorithm
        autoMaxBandwidthEnabled (boolean, required): auto max bandwidth
        dhgroup (string, required): Diffie-Hellman Group
        dpdDelay (number, required): Dead Peer Detection delay time in seconds
        dpdRetry (number, required): Dead Peer Detection Retry Count
        encryptionAlgorithm (string, required): IPsec encryption algorithm
        exchangeMode (string, required): IKE Phase 1 Mode
        idStr (string, optional): IKE Identifier string
        idType (string, optional): IKE Identifier type
        ikeAuthenticationAlgorithm (string, required): IKE authentication algorithm
        ikeEncryptionAlgorithm (string, required): IKE encryption algorithm
        ikeLifetime (number, required): IKE Lifetime
        ikeVersion (integer, required): IKE version, 1 or 2
        ipsecAntiReplayWindow (string, required): IPsec Anti-replay Window
        lifebytes (number, required): IPsec Lifetime in megabytes
        lifetime (number, required): IPsec Lifetime in minutes
        mode (string, required): Pass through tunnel mode
        pfs (boolean, required): Perfect Forward Secrecy Group (disabled)
        pfsgroup (string, required): Perfect Forward Secrecy Group
        presharedKey (string, optional): pre-shared key

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_TUNNEL_SETTING
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if admin is not None:
        data["admin"] = admin
    if authenticationAlgorithm is not None:
        data["authenticationAlgorithm"] = authenticationAlgorithm
    if autoMaxBandwidthEnabled is not None:
        data["autoMaxBandwidthEnabled"] = autoMaxBandwidthEnabled
    if dhgroup is not None:
        data["dhgroup"] = dhgroup
    if dpdDelay is not None:
        data["dpdDelay"] = dpdDelay
    if dpdRetry is not None:
        data["dpdRetry"] = dpdRetry
    if encryptionAlgorithm is not None:
        data["encryptionAlgorithm"] = encryptionAlgorithm
    if exchangeMode is not None:
        data["exchangeMode"] = exchangeMode
    if idStr is not None:
        data["idStr"] = idStr
    if idType is not None:
        data["idType"] = idType
    if ikeAuthenticationAlgorithm is not None:
        data["ikeAuthenticationAlgorithm"] = ikeAuthenticationAlgorithm
    if ikeEncryptionAlgorithm is not None:
        data["ikeEncryptionAlgorithm"] = ikeEncryptionAlgorithm
    if ikeLifetime is not None:
        data["ikeLifetime"] = ikeLifetime
    if ikeVersion is not None:
        data["ikeVersion"] = ikeVersion
    if ipsecAntiReplayWindow is not None:
        data["ipsecAntiReplayWindow"] = ipsecAntiReplayWindow
    if lifebytes is not None:
        data["lifebytes"] = lifebytes
    if lifetime is not None:
        data["lifetime"] = lifetime
    if mode is not None:
        data["mode"] = mode
    if pfs is not None:
        data["pfs"] = pfs
    if pfsgroup is not None:
        data["pfsgroup"] = pfsgroup
    if presharedKey is not None:
        data["presharedKey"] = presharedKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_vti_subnet():
    """
    Get VTI Subnet and Mask for the AWS Subnet Global Pool

    Endpoint: GET /thirdPartyServices/awstgnm/vti/cidr

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_vti_subnet(ipAddress, mask):
    """
    Update VTI Subnet and Mask for the AWS Subnet Global Pool

    Endpoint: POST /gms/vti/cidr

    Parameters:
        ipAddress (string, required): Subnet IP Address
        mask (string, required): Subnet Mask

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR
    data = {}
    if ipAddress is not None:
        data["ipAddress"] = ipAddress
    if mask is not None:
        data["mask"] = mask

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_vti_subnets(reserved=None):
    """
    Get all VTI Subnets from AWS Subnet Global Pool

    Endpoint: GET /thirdPartyServices/awstgnm/vti/cidr/subnets

    Parameters:
        reserved (string, optional): Returns list of reserved subnet for reserved = true and unreserved subnets for reserved = false.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR_SUBNETS
    query_params = []
    if reserved is not None:
        query_params.append(f"reserved={reserved}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_list_aws():
    """
    Returns list of AWS Zones for Transit Gateway in Global Network.

    Endpoint: GET /thirdPartyServices/awstgnm/zone

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_aws_zones():
    """
    Set AWS Zones for Transit Gateway in Global Network.

    Set AWS zones config

    Endpoint: POST /thirdPartyServices/awstgnm/zone

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_zones():
    """
    Returns list of zones for default segment for AWS Transit Gateway in global network.

    Endpoint: GET /thirdPartyServices/awstgnm/zoneForDefaultSegment

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AWSTGNM_ZONE_FOR_DEFAULT_SEGMENT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_vti_subnet():
    """
    Get VTI Subnet and Mask for the Azure Subnet Global Pool

    Endpoint: GET /gms/vti/cidr

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_vti_subnet(ipAddress, mask):
    """
    Update VTI Subnet and Mask for the Azure Subnet Global Pool

    Endpoint: POST /gms/vti/cidr

    Parameters:
        ipAddress (string, required): Subnet IP Address
        mask (string, required): Subnet Mask

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR
    data = {}
    if ipAddress is not None:
        data["ipAddress"] = ipAddress
    if mask is not None:
        data["mask"] = mask

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_azure():
    """
    Returns list of Azure VPN Sites created for appliances associated to Virtual Wan.

    Endpoint: GET /thirdPartyServices/azure/azureconfigurations

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_CONFIGURATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gets_azure_vwan_vpn_connection_bgp_peer_appliance_status(nePk, interfaceLabel=None, siteId=None):
    """
    Gets Azure VWAN VPN Connection BGP Peer Status of appliance

    Endpoint: GET /thirdPartyServices/azure/connectionStatus

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        interfaceLabel (string, optional): interfaceLabel id will retrieve the BGP Peer status for a particular VPN Connection.
        siteId (string, optional): siteId will retrieve the BGP Peer status for a particular VPN Connection to Azure VPN Site.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_STATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if interfaceLabel is not None:
        query_params.append(f"interfaceLabel={interfaceLabel}")
    if siteId is not None:
        query_params.append(f"siteId={siteId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_returns_azure_vwan_connectivity_status():
    """
    Returns Azure VWAN connectivity status

    The possible results are: 0 - Not Connected, 1 - Connected.

    Endpoint: GET /thirdPartyServices/azure/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_recommended_tunnel():
    """
    Returns recommended tunnel setting for Azure

    Endpoint: GET /thirdPartyServices/azure/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_primary_interface():
    """
    Get primary interface label order configured using which Vpn Sites will be created in Azure.

    Get primary interface label order configured using which Vpn Sites will be created in Azure.

    Endpoint: GET /thirdPartyServices/azure/interfaces

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_primary_interface(ids):
    """
    Set primary interface label order configured using which Vpn Sites will be created in Azure.

    Endpoint: POST /thirdPartyServices/azure/interfaces

    Parameters:
        ids (array, required): Two arrays of interfaces for which vpn sites would be created on Azure Virtual WAN.Currently only primary interfaces are supported. Example: [[2,6],[]]

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES
    data = {}
    if ids is not None:
        data["ids"] = ids

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_azure_orchestration():
    """
    Returns Azure Orchestration Pause state

    Endpoint: GET /thirdPartyServices/azure/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_azure():
    """
    Posts Azure Orchestration Pause state

    Endpoint: POST /thirdPartyServices/azure/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_azure_subscription(deletionType=None):
    """
    Delete Azure Subscription

    Endpoint: DELETE /thirdPartyServices/azure/subscription

    Parameters:
        deletionType (string, optional): deletionType value can be one of deleteSubscription or forceDeleteSubscription

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION
    query_params = []
    if deletionType is not None:
        query_params.append(f"deletionType={deletionType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_azure_subscription():
    """
    Returns Azure subscription

    Endpoint: GET /thirdPartyServices/azure/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(blobUrlLocation, clientId, clientSecret, storageAccountKey, storageAccountName, subscriptionId, tenantId):
    """
    Add/Update Azure Subscription

    Endpoint: POST /thirdPartyServices/azure/subscription

    Parameters:
        blobUrlLocation (string, required): storage account key
        clientId (string, required): client id
        clientSecret (string, required): client secret key
        storageAccountKey (string, required): storage account key
        storageAccountName (string, required): storage account name
        subscriptionId (string, required): subscription id
        tenantId (string, required): tenant id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION
    data = {}
    if blobUrlLocation is not None:
        data["blobUrlLocation"] = blobUrlLocation
    if clientId is not None:
        data["clientId"] = clientId
    if clientSecret is not None:
        data["clientSecret"] = clientSecret
    if storageAccountKey is not None:
        data["storageAccountKey"] = storageAccountKey
    if storageAccountName is not None:
        data["storageAccountName"] = storageAccountName
    if subscriptionId is not None:
        data["subscriptionId"] = subscriptionId
    if tenantId is not None:
        data["tenantId"] = tenantId

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_tunnel_settings():
    """
    Get tunnel settings configured to build Azure Virtual WAN pass through tunnels.

    Get tunnel settings configured to build Azure Virtual WAN pass through tunnels.

    Endpoint: GET /thirdPartyServices/azure/tunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_TUNNEL_SETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_tunnel_settings():
    """
    Set tunnel settings configured to build Azure pass through tunnels.

    Set tunnel settings configured to build Azure pass through tunnels.

    Endpoint: POST /thirdPartyServices/azure/tunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_TUNNEL_SETTING
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_virtual():
    """
    Returns Appliance to Virtual WAN association for Azure

    Endpoint: GET /thirdPartyServices/azure/virtualWanAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance(vWAN_East=None, vWAN_West=None):
    """
    Posts Appliance to Virtual WAN association for Azure

    Endpoint: POST /thirdPartyServices/azure/virtualWanAssociation

    Parameters:
        vWAN_East (array, optional): An array of appliance IDs (nePks) of appliances associated to the Azure Virtual WAN with name vWAN_East.
        vWAN_West (array, optional): An array of appliance IDs (nePks) of appliances associated to the Azure Virtual WAN with name vWAN_West.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN
    data = {}
    if vWAN_East is not None:
        data["vWAN_East"] = vWAN_East
    if vWAN_West is not None:
        data["vWAN_West"] = vWAN_West

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_azure():
    """
    Returns Appliance to Azure VHub, Route Server and Load Balancer Association

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/applianceAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_APPLIANCEASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance():
    """
    Posts Appliance to Azure VHub, Route Server and Load Balancer association

    Set the applaince to VHub, Route Server and Load Balancer association.

    Endpoint: POST /thirdPartyServices/azure/lan-side-connectivity/applianceAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_APPLIANCEASSOCIATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_virtual():
    """
    Returns list of Virtual Hubs associated with the subscription

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/virtualHubs

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_VIRTUALHUBS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_route():
    """
    Returns list of Route Servers associated with the subscription

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/routeServers

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_ROUTESERVERS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_load():
    """
    Returns list of Load Balancers associated with the subscription.

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/loadBalancers

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_LOADBALANCERS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_primary_interface():
    """
    Get primary interface label order configured using which the lan side connectivity to Azure artifact will be established.

    Get primary interface label order configured using which the lan side connectivity to Azure artifact will be established..

    Endpoint: GET /thirdPartyServices/azure/lanInterfaces

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LANINTERFACES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_primary_interface(ids):
    """
    Set primary interface label order configured using which the lan side connectivity to Azure artifact will be established.

    Endpoint: POST /thirdPartyServices/azure/lanInterfaces

    Parameters:
        ids (array, required): Two arrays of interfaces for which vpn sites would be created on Azure Virtual WAN.Currently only primary interfaces are supported. Example: [[2,6],[]]

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LANINTERFACES
    data = {}
    if ids is not None:
        data["ids"] = ids

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_returns_list_azure_lan_configurations_which_is_used_to_show_in_connection_tab_status():
    """
    Returns list of Azure LAN configurations which is used to show in the connection status tab.

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/azureLanConfigurations

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_AZURELANCONFIGURATIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_azure():
    """
    Returns list of Azure regions with region id to display region name mapping associated with the Azure account.

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/regions

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_REGIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_rescource_configurations():
    """
    Returns rescource configurations for cloud deployed edge connects. 

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/azureConfiguration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_AZURECONFIGURATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_rescource():
    """
    Posts rescource configurations for cloud deployed edge connects 

    Set rescource configurations for cloud deployed edge connects 

    Endpoint: POST /thirdPartyServices/azure/lan-side-connectivity/azureConfiguration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_AZURECONFIGURATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_lan_side():
    """
    Returns LAN side subscription for Azure 

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/lanSideSubscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_LANSIDESUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_lan(Id, name, subscriptionId, tenantId, clientId, clientSecret, comment=None):
    """
    Posts LAN side subscription for Azure

    Endpoint: POST /thirdPartyServices/azure/lan-side-connectivity/lanSideSubscription

    Parameters:
        Id (string, required): id
        name (string, required): account name
        subscriptionId (string, required): subscription id
        tenantId (string, required): tenant id
        clientId (string, required): client id
        clientSecret (string, required): client secret key
        comment (string, optional): comment

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_LANSIDESUBSCRIPTION
    data = {}
    if Id is not None:
        data["Id"] = Id
    if name is not None:
        data["name"] = name
    if subscriptionId is not None:
        data["subscriptionId"] = subscriptionId
    if tenantId is not None:
        data["tenantId"] = tenantId
    if clientId is not None:
        data["clientId"] = clientId
    if clientSecret is not None:
        data["clientSecret"] = clientSecret
    if comment is not None:
        data["comment"] = comment

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_azure_lan():
    """
    Delete Azure Lan Side Subscription

    Make sure to remove association of appliances to Azure VHub, Route Server and Load Balancer and there are no more Azure information displayed in corresponding tables to delete Azure Subscription.

    Endpoint: DELETE /thirdPartyServices/azure/lan-side-connectivity/lanSideSubscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_LANSIDESUBSCRIPTION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_returns_azure_vhub_connectivity_status():
    """
    Returns Azure VHub connectivity status

    The possible results are: 0 - Not Connected, 1 - Connected.

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_polling_interval():
    """
    Return polling interval in seconds to get the latest Virtual WAN Hub, Route Server, and Internal Load Balancer config from Azure portal.  

    By default this value is 600 (10 minutes)

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/pollingInterval

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_POLLINGINTERVAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gets_all_bgp_for_corresponding_bgp_endpoint_on_azure_side_for_appliance_status(nePk):
    """
    Gets all BGP status for the corresponding BGP endpoint on Azure side for an appliance.

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/connectionStatus

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_CONNECTIONSTATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_azure_network():
    """
    Returns Azure Network Manger LAN Side Connectivity Orchestration Pause state

    Endpoint: GET /thirdPartyServices/azure/lan-side-connectivity/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_azure_network(paused):
    """
    Set Azure Network Manger LAN Side Connectivity pause orchestration configuration.

    Endpoint: POST /thirdPartyServices/azure/lan-side-connectivity/pauseOrchestration

    Parameters:
        paused (boolean, required): True means paused, false means resumed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AZURE_LAN_SIDE_CONNECTIVITY_PAUSEORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_clearpass_policy(id):
    """
    Delete ClearPass Policy Manager account configuration.

    Endpoint: DELETE /thirdPartyServices/clearpass/accounts

    Parameters:
        id (integer, required): account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_clearpass_policy(id=None):
    """
    Get ClearPass Policy Manager account details using ID

    Endpoint: GET /thirdPartyServices/clearpass/accounts

    Parameters:
        id (integer, optional): account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_clearpass_policy(paused):
    """
    Update ClearPass Policy Manager account configuration.

    Endpoint: POST /thirdPartyServices/clearpass/pauseOrchestration

    Parameters:
        paused (boolean, required): True means paused, false means resumed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_ACCOUNTS
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_new_clearpass():
    """
    Add new ClearPass Policy Manager account.

    Add new ClearPass Policy Manager account.

    Endpoint: POST /thirdPartyServices/clearpass/accounts

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_ACCOUNTS
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def update_pause_individual(id, isPaused):
    """
    Pause individual ClearPass Policy Manager orchestration.

    Endpoint: PUT /thirdPartyServices/clearpass/accounts/pause

    Parameters:
        id (integer, required): account id
        isPaused (boolean, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_ACCOUNTS_PAUSE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if isPaused is not None:
        query_params.append(f"isPaused={isPaused}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, {})
    
    # Validate response
    return response
def get_all_clearpass_policy(id):
    """
    Get all ClearPass Policy Manager configuration

    Endpoint: GET /thirdPartyServices/clearpass/configurations

    Parameters:
        id (integer, required): account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_CONFIGURATIONS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_clearpass_policy_manager_account_connectivity_status(id):
    """
    Get ClearPass Policy Manager account connectivity status

    Endpoint: GET /thirdPartyServices/clearpass/connectivity

    Parameters:
        id (integer, required): account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_CONNECTIVITY
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_posts_clearpass():
    """
    Posts ClearPass Policy Manager login event

    CPPM uses this API to post login event

    Endpoint: POST /thirdPartyServices/clearpass/event/login

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_EVENT_LOGIN
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_clearpass():
    """
    Posts ClearPass Policy Manager logout event

    CPPM uses this API to post logout event

    Endpoint: POST /thirdPartyServices/clearpass/event/logout

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_EVENT_LOGOUT
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_filter_clearpass(startTime, endTime, ip=None, username=None, limit=None, type=None):
    """
    Filter ClearPass Policy Manager events

    Endpoint: GET /thirdPartyServices/clearpass/events/filter

    Parameters:
        startTime (number, required): epoch timestamp in milliseconds
        endTime (number, required): epoch timestamp in milliseconds
        ip (string, optional)
        username (string, optional)
        limit (integer, optional): default limit is 10000
        type (integer, optional): Event filter type. Please specify one of these values [All, Active, Historical]

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_EVENTS_FILTER
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if username is not None:
        query_params.append(f"username={username}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if type is not None:
        query_params.append(f"type={type}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_username_role(ip, type=None, startTime=None, endTime=None):
    """
    Get username and role list for given IP and time range

    Endpoint: GET /thirdPartyServices/clearpass/events/filter/userinfo

    Parameters:
        ip (integer, required)
        type (number, optional): flow - Filters the username and role for each flows that are within the given time range
        startTime (number, optional): epoch timestamp in milliseconds
        endTime (number, optional): epoch timestamp in milliseconds

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_EVENTS_FILTER_USERINFO
    query_params = []
    if ip is not None:
        query_params.append(f"ip={ip}")
    if type is not None:
        query_params.append(f"type={type}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_clearpass_policy():
    """
    Get ClearPass Policy Manager pause orchestration.

    Get ClearPass Policy Manager pause orchestration.

    Endpoint: GET /thirdPartyServices/clearpass/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_clearpass_policy(paused):
    """
    Set ClearPass Policy Manager pause orchestration.

    Set ClearPass Policy Manager pause orchestration.

    Endpoint: POST /thirdPartyServices/clearpass/pauseOrchestration

    Parameters:
        paused (boolean, required): True means paused, false means resumed

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_PAUSEORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_reset_clearpass(id, service):
    """
    Reset ClearPass Policy Manager service endpoint

    Endpoint: PUT /thirdPartyServices/clearpass/service/reset

    Parameters:
        id (integer, required): account id
        service (string, required): Valid service names [context_server, login_context_server_action, logout_context_server_action] 

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_SERVICE_RESET
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if service is not None:
        query_params.append(f"service={service}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, {})
    
    # Validate response
    return response
def get_clearpass_policy_manager_service_endpoint_status(id):
    """
    Get ClearPass Policy Manager service endpoint status

    Endpoint: GET /thirdPartyServices/clearpass/service/status

    Parameters:
        id (integer, required): account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_CLEARPASS_SERVICE_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_service_orchestration(serviceId):
    """
    Returns Service Orchestration BIO Breakout state

    Endpoint: GET /thirdPartyServices/serviceOrchestration/pauseOrchestration

    Parameters:
        serviceId (integer, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_BIOBREAKOUT
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_service_orchestration(serviceId, paused):
    """
    Set Service Orchestration BIO Breakout state.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/pauseOrchestration

    Parameters:
        serviceId (integer, required): Service ID
        paused (boolean, required): true means paused, false means resumed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_BIOBREAKOUT
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def is_serviceOrchestration_ipslaSetting_enabled(serviceId):
    """
    Enable/Disable IPSLA settings for Service Provider

    Endpoint: GET /thirdPartyServices/serviceOrchestration/ipslaSetting

    Parameters:
        serviceId (string, required): Service ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_IPSLA_SETTINGS_TO_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_serviceOrchestration_ipslaSetting_enable(serviceId, enableIpslaRuleOrchestration=None, thirdPartyIPSLARuleDestination=None):
    """
    Enable/Disable IPSLA Settings for Service Provider.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/ipslaSetting

    Parameters:
        serviceId (string, required): Service ID
        enableIpslaRuleOrchestration (boolean, optional): Enable IP SLA setting for the service
        thirdPartyIPSLARuleDestination (object, optional): IP SLA rule

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_IPSLA_SETTINGS_TO_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if enableIpslaRuleOrchestration is not None:
        data["enableIpslaRuleOrchestration"] = enableIpslaRuleOrchestration
    if thirdPartyIPSLARuleDestination is not None:
        data["thirdPartyIPSLARuleDestination"] = thirdPartyIPSLARuleDestination

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ipsla_settings(serviceId):
    """
    Returns IPSLA settings for Service Provider

    Endpoint: GET /thirdPartyServices/serviceOrchestration/ipslaRuleDestination

    Parameters:
        serviceId (string, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_IPSLARULEDESTINATIONR
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_posts_ipsla(sourceInterface=None, type=None, destination=None, proxyAddress=None, proxyPort=None, userAgent=None, httpTimeout=None, keepAliveInterval=None, upThreshold=None, downThreshold=None, interval=None, samplingWindow=None, upLoss=None, downLoss=None, upLatency=None, downLatency=None, metricCombination=None, routeLabelId=None):
    """
    Posts IPSLA Settings for Service Provider.

    Endpoint: POST /thirdPartyServices/netskope/ipslaRuleDestination

    Parameters:
        sourceInterface (string, optional): sourceInterface
        type (string, optional): default to ip-monitor
        destination (string, optional): Destination address
        proxyAddress (string, optional): Proxy Address
        proxyPort (integer, optional): Proxy Port
        userAgent (string, optional): UserAgent
        httpTimeout (integer, optional): Http Timeout
        keepAliveInterval (integer, optional): Polling Frequency = 1
        upThreshold (integer, optional): Up Threshold = 3
        downThreshold (integer, optional): Down Threshold = 30
        interval (integer, optional): Interval = 30
        samplingWindow (integer, optional): Rolling average window for Loss and Latency
        upLoss (integer, optional): UP Loss
        downLoss (integer, optional): Down Loss
        upLatency (integer, optional): Up Latency
        downLatency (integer, optional): Down Latency
        metricCombination (string, optional): Loss OR Latency, Loss AND Latency
        routeLabelId (integer, optional): Route label id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_IPSLARULEDESTINATIONR
    data = {}
    if sourceInterface is not None:
        data["sourceInterface"] = sourceInterface
    if type is not None:
        data["type"] = type
    if destination is not None:
        data["destination"] = destination
    if proxyAddress is not None:
        data["proxyAddress"] = proxyAddress
    if proxyPort is not None:
        data["proxyPort"] = proxyPort
    if userAgent is not None:
        data["userAgent"] = userAgent
    if httpTimeout is not None:
        data["httpTimeout"] = httpTimeout
    if keepAliveInterval is not None:
        data["keepAliveInterval"] = keepAliveInterval
    if upThreshold is not None:
        data["upThreshold"] = upThreshold
    if downThreshold is not None:
        data["downThreshold"] = downThreshold
    if interval is not None:
        data["interval"] = interval
    if samplingWindow is not None:
        data["samplingWindow"] = samplingWindow
    if upLoss is not None:
        data["upLoss"] = upLoss
    if downLoss is not None:
        data["downLoss"] = downLoss
    if upLatency is not None:
        data["upLatency"] = upLatency
    if downLatency is not None:
        data["downLatency"] = downLatency
    if metricCombination is not None:
        data["metricCombination"] = metricCombination
    if routeLabelId is not None:
        data["routeLabelId"] = routeLabelId

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_recommend_tunnel():
    """
    Returns recommend tunnel setting for Service Orchestration

    Endpoint: GET /thirdPartyServices/serviceOrchestration/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_primary_backup(serviceId):
    """
    Get primary and backup interface labels configured for a Service Provider.

    Get primary and backup interface labels configured for Service Provider. Example: [["2","6"],["1"]]

    Endpoint: GET /thirdPartyServices/serviceOrchestration/interfaces

    Parameters:
        serviceId (integer, required): Service ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ADD_INTERFACE_LABELS_TO_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_primary_backup(serviceId, ids):
    """
    Set primary and/or backup interfaces for a Service Provider.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/interfaces

    Parameters:
        serviceId (integer, required): Service ID
        ids (array, required): Two arrays of interfaces configured to build Pass through tunnels to Service Provider

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ADD_INTERFACE_LABELS_TO_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if ids is not None:
        data["ids"] = ids

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_service_orchestration(serviceId):
    """
    Returns Service Orchestration Pause state

    Endpoint: GET /thirdPartyServices/serviceOrchestration/pauseOrchestration

    Parameters:
        serviceId (integer, required): Service ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_PAUSE_RESUME_ORCHESTRATION
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_service_orchestration(serviceId, paused):
    """
    Set Service Orchestration Pause state.

    Set Service Orchestration Pause state.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/pauseOrchestration

    Parameters:
        serviceId (integer, required): Service ID
        paused (boolean, required): true means paused, false means resumed

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_PAUSE_RESUME_ORCHESTRATION
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_remote(serviceId):
    """
    Returns appliance to remote endpoint association.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/remoteEndPointAssociations

    Parameters:
        serviceId (integer, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_REMOTE_ENDPINT_ASSOCIATIONS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def updates_appliance(serviceId, _1=None, _2=None):
    """
    Updates appliance to remote endpoint association.

    Updates appliance to remote endpoint association.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/remoteEndPointAssociations

    Parameters:
        serviceId (integer, required): Service ID
        _1 (array, optional): An array of appliance IDs (nePks) of appliances associated to the Remote Endpoint ID ("1").
        _2 (array, optional): An array of appliance IDs (nePks) of appliances associated to the Remote Endpoint ID ("2").

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_REMOTE_ENDPINT_ASSOCIATIONS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if _1 is not None:
        data["1"] = _1
    if _2 is not None:
        data["2"] = _2

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_list_remote(serviceId, remoteEndpoints=None):
    """
    Add list of Remote Endpoints to existing remote endpoints of the Service Provider.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/remoteEndpoints/addEndpoints

    Parameters:
        serviceId (integer, required): Service ID
        remoteEndpoints (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ADD_REMOTE_ENDPOINT_TO_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if remoteEndpoints is not None:
        data["remoteEndpoints"] = remoteEndpoints

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def deletes_remote(serviceId):
    """
    Deletes Remote Endpoint entries

    Endpoint: DELETE /thirdPartyServices/serviceOrchestration/remoteEndpoints

    Parameters:
        serviceId (integer, required): Service ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ALL_REMOTE_END_POINTS_OF_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_remote_endpoints(serviceId):
    """
    Get remote endpoints for service id.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/remoteEndpoints

    Parameters:
        serviceId (string, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ALL_REMOTE_END_POINTS_OF_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_remote_endpoints(serviceId, remoteEndpoints=None):
    """
    Set Remote Endpoints list for the service.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/remoteEndpoints

    Parameters:
        serviceId (integer, required): Service ID
        remoteEndpoints (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ALL_REMOTE_END_POINTS_OF_SERVICE_ID
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if remoteEndpoints is not None:
        data["remoteEndpoints"] = remoteEndpoints

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_list_service(serviceId):
    """
    Returns list of Service Provider Connections created for appliances associated to Remote Endpoints.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/serviceConfigurationEntries

    Parameters:
        serviceId (integer, required): Service ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_TUNNEL_CONNECTION_STATUS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_gets_all_serviceprovider_tunnels_with_ip_sla_s_appliance_response_contains_nepk_labelid_connectionstatus_map_status(serviceId, nePk):
    """
    Gets all ServiceProvider Tunnels with IP SLA's status of the appliance. The response contains <nePk_labelId>, <connectionStatus> map.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/connectionStatus

    Parameters:
        serviceId (integer, required): serviceId is the unique identifier for a service
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_CONNECTIONSTATUS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_service_providers(serviceId):
    """
    Get all Service Providers configured for Third Party Orchestration

    Endpoint: GET /thirdPartyServices/serviceOrchestration/serviceProviders

    Parameters:
        serviceId (string, required): serviceId is the unique identifier for a service

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICE_ID_TO_NAME
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def gets_serviceprovider(serviceId):
    """
    Gets ServiceProvider Tunnel IKE identifier - local, primary remote, backup remote identifiers for every network interface.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/tunnelIdentifiers

    Parameters:
        serviceId (string, required): serviceId is the unique identifier for a service

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_TUNNELIDENTIFIERS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_service_providers(serviceId):
    """
    Get all Service Providers configured for Third Party Orchestration

    Endpoint: GET /thirdPartyServices/serviceOrchestration/serviceProviders

    Parameters:
        serviceId (string, required): serviceId is the unique identifier for a service

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICE_PROVIDERS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_new_service(serviceId, serviceName, servicePrefix, bioBreakout=None, serviceIcon=None):
    """
    Add new Service Provider

    Endpoint: POST /thirdPartyServices/serviceOrchestration/serviceProviders

    Parameters:
        serviceId (string, required): serviceId is the unique identifier for a service
        bioBreakout (integer, optional): Is service configured to use BIO Breakout
        serviceIcon (string, optional): Service Provider icon
        serviceName (string, required): service provider name
        servicePrefix (string, required): service provider prefix used for Pass through tunnel alias

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICE_PROVIDERS
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if bioBreakout is not None:
        data["bioBreakout"] = bioBreakout
    if serviceIcon is not None:
        data["serviceIcon"] = serviceIcon
    if serviceName is not None:
        data["serviceName"] = serviceName
    if servicePrefix is not None:
        data["servicePrefix"] = servicePrefix

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_tunnel_settings(serviceId):
    """
    Get tunnel settings configured for a Service Provider.

    Get tunnel settings configured for a Service Provider.

    Endpoint: GET /thirdPartyServices/serviceOrchestration/tunnelSetting

    Parameters:
        serviceId (integer, required): Service ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_TUNNELSETTING
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_tunnel_settings(serviceId, admin, authenticationAlgorithm, autoMaxBandwidthEnabled, dhgroup, dpdDelay, dpdRetry, encryptionAlgorithm, exchangeMode, ikeAuthenticationAlgorithm, ikeEncryptionAlgorithm, ikeLifetime, ikeVersion, ipsecAntiReplayWindow, lifebytes, lifetime, mode, pfs, pfsgroup, idStr=None, idType=None, presharedKey=None):
    """
    Set tunnel settings for a Service Provider.

    Set tunnel settings for a Service Provider.

    Endpoint: POST /thirdPartyServices/serviceOrchestration/tunnelSetting

    Parameters:
        serviceId (integer, required): Service ID
        admin (string, required): admin status
        authenticationAlgorithm (string, required): IPsec authentication algorithm
        autoMaxBandwidthEnabled (boolean, required): auto max bandwidth
        dhgroup (string, required): Diffie-Hellman Group
        dpdDelay (number, required): Dead Peer Detection delay time in seconds
        dpdRetry (number, required): Dead Peer Detection Retry Count
        encryptionAlgorithm (string, required): IPsec encryption algorithm
        exchangeMode (string, required): IKE Phase 1 Mode
        idStr (string, optional): IKE Identifier string
        idType (string, optional): IKE Identifier type
        ikeAuthenticationAlgorithm (string, required): IKE authentication algorithm
        ikeEncryptionAlgorithm (string, required): IKE encryption algorithm
        ikeLifetime (number, required): IKE Lifetime
        ikeVersion (integer, required): IKE version, 1 or 2
        ipsecAntiReplayWindow (string, required): IPsec Anti-replay Window
        lifebytes (number, required): IPsec Lifetime in megabytes
        lifetime (number, required): IPsec Lifetime in minutes
        mode (string, required): Pass through tunnel mode
        pfs (boolean, required): Perfect Forward Secrecy Group (disabled)
        pfsgroup (string, required): Perfect Forward Secrecy Group
        presharedKey (string, optional): pre-shared key

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_SERVICEORCHESTRATION_TUNNELSETTING
    query_params = []
    if serviceId is not None:
        query_params.append(f"serviceId={serviceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if admin is not None:
        data["admin"] = admin
    if authenticationAlgorithm is not None:
        data["authenticationAlgorithm"] = authenticationAlgorithm
    if autoMaxBandwidthEnabled is not None:
        data["autoMaxBandwidthEnabled"] = autoMaxBandwidthEnabled
    if dhgroup is not None:
        data["dhgroup"] = dhgroup
    if dpdDelay is not None:
        data["dpdDelay"] = dpdDelay
    if dpdRetry is not None:
        data["dpdRetry"] = dpdRetry
    if encryptionAlgorithm is not None:
        data["encryptionAlgorithm"] = encryptionAlgorithm
    if exchangeMode is not None:
        data["exchangeMode"] = exchangeMode
    if idStr is not None:
        data["idStr"] = idStr
    if idType is not None:
        data["idType"] = idType
    if ikeAuthenticationAlgorithm is not None:
        data["ikeAuthenticationAlgorithm"] = ikeAuthenticationAlgorithm
    if ikeEncryptionAlgorithm is not None:
        data["ikeEncryptionAlgorithm"] = ikeEncryptionAlgorithm
    if ikeLifetime is not None:
        data["ikeLifetime"] = ikeLifetime
    if ikeVersion is not None:
        data["ikeVersion"] = ikeVersion
    if ipsecAntiReplayWindow is not None:
        data["ipsecAntiReplayWindow"] = ipsecAntiReplayWindow
    if lifebytes is not None:
        data["lifebytes"] = lifebytes
    if lifetime is not None:
        data["lifetime"] = lifetime
    if mode is not None:
        data["mode"] = mode
    if pfs is not None:
        data["pfs"] = pfs
    if pfsgroup is not None:
        data["pfsgroup"] = pfsgroup
    if presharedKey is not None:
        data["presharedKey"] = presharedKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_zscaler():
    """
    Returns Appliance to Zscaler association

    Endpoint: GET /thirdPartyServices/zscaler/applianceAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance(enabled=None):
    """
    Posts Appliance to Zscaler association

    Endpoint: POST /thirdPartyServices/zscaler/applianceAssociation

    Parameters:
        enabled (array, optional): An array of appliance IDs (nePks), priority and lastUpdatedTime of appliances associated to the Zscaler.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ASSOCIATION
    data = {}
    if enabled is not None:
        data["enabled"] = enabled

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_zscaler_configuration():
    """
    Returns Zscaler configuration, including tunnel setting, selected interface label order

    Endpoint: GET /thirdPartyServices/zscaler/configuration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_returns_zscaler(interfaces, locationSetting, tunnelSetting=None):
    """
    Update Returns Zscaler configuration, including tunnel setting, selected interface label order

    Endpoint: POST /thirdPartyServices/zscaler/configuration

    Parameters:
        interfaces (array, required): interface label order, e.g [['1', '2'],['3']], the first array element is for primary interfaces, the second arry element in the array is for backup interfaces
        locationSetting (object, required): Zscaler Security setting for location. Currently, Orchestrator does not manager this setting.
        tunnelSetting (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION
    data = {}
    if interfaces is not None:
        data["interfaces"] = interfaces
    if locationSetting is not None:
        data["locationSetting"] = locationSetting
    if tunnelSetting is not None:
        data["tunnelSetting"] = tunnelSetting

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_returns_zscaler_connectivity_status():
    """
    Returns Zscaler connectivity status

    Endpoint: GET /thirdPartyServices/zscaler/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_zscaler():
    """
    Returns Appliance to Zscaler countries

    Endpoint: GET /thirdPartyServices/zscaler/countries

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_COUNTRIES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_standard():
    """
    Posts Standard Alpha2 country to Zscaler country. Use | as separator to add more mappings.

    Endpoint: POST /thirdPartyServices/zscaler/countries

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_COUNTRIES
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_countries():
    """
    Returns list of countries with ISO 2 code to Zscaler country.

    Endpoint: GET /thirdPartyServices/zscaler/defaultCountries

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_DEFAULTCOUNTRIES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_zscaler():
    """
    Returns Appliance to Zscaler default timezones

    Endpoint: GET /thirdPartyServices/zscaler/defaultTimezones

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_DEFAULTTIMEZONES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_recommend_tunnel():
    """
    Returns recommend tunnel setting for Zscaler

    Endpoint: GET /thirdPartyServices/zscaler/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ipsla_settings():
    """
    Returns IPSLA settings for Zscaler

    Endpoint: GET /thirdPartyServices/zscaler/ipslaRuleDestination

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLARULER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_posts_ipsla(sourceInterface=None, type=None, destination=None, proxyAddress=None, proxyPort=None, userAgent=None, httpTimeout=None, keepAliveInterval=None, upThreshold=None, downThreshold=None, interval=None, samplingWindow=None, upLoss=None, downLoss=None, upLatency=None, downLatency=None, metricCombination=None, routeLabelId=None):
    """
    Posts IPSLA Settings for Zscaler.

    Endpoint: POST /thirdPartyServices/zscaler/ipslaRuleDestination

    Parameters:
        sourceInterface (string, optional): sourceInterface
        type (string, optional): default to ip-monitor
        destination (string, optional): Destination address
        proxyAddress (string, optional): Proxy Address
        proxyPort (integer, optional): Proxy Port
        userAgent (string, optional): UserAgent
        httpTimeout (integer, optional): Http Timeout
        keepAliveInterval (integer, optional): Polling Frequency = 1
        upThreshold (integer, optional): Up Threshold = 3
        downThreshold (integer, optional): Down Threshold = 30
        interval (integer, optional): Interval = 30
        samplingWindow (integer, optional): Rolling average window for Loss and Latency
        upLoss (integer, optional): UP Loss
        downLoss (integer, optional): Down Loss
        upLatency (integer, optional): Up Latency
        downLatency (integer, optional): Down Latency
        metricCombination (string, optional): Loss OR Latency, Loss AND Latency
        routeLabelId (integer, optional): Route label id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLARULER
    data = {}
    if sourceInterface is not None:
        data["sourceInterface"] = sourceInterface
    if type is not None:
        data["type"] = type
    if destination is not None:
        data["destination"] = destination
    if proxyAddress is not None:
        data["proxyAddress"] = proxyAddress
    if proxyPort is not None:
        data["proxyPort"] = proxyPort
    if userAgent is not None:
        data["userAgent"] = userAgent
    if httpTimeout is not None:
        data["httpTimeout"] = httpTimeout
    if keepAliveInterval is not None:
        data["keepAliveInterval"] = keepAliveInterval
    if upThreshold is not None:
        data["upThreshold"] = upThreshold
    if downThreshold is not None:
        data["downThreshold"] = downThreshold
    if interval is not None:
        data["interval"] = interval
    if samplingWindow is not None:
        data["samplingWindow"] = samplingWindow
    if upLoss is not None:
        data["upLoss"] = upLoss
    if downLoss is not None:
        data["downLoss"] = downLoss
    if upLatency is not None:
        data["upLatency"] = upLatency
    if downLatency is not None:
        data["downLatency"] = downLatency
    if metricCombination is not None:
        data["metricCombination"] = metricCombination
    if routeLabelId is not None:
        data["routeLabelId"] = routeLabelId

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def is_zscaler_ipslaSetting_enabled():
    """
    Enable/Disable IPSLA settings for Zscaler

    Endpoint: GET /thirdPartyServices/zscaler/ipslaSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLASETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_zscaler_ipslaSetting_enable(enableIpslaRuleOrchestration=None):
    """
    Enable/Disable IPSLA Settings for Zscaler.

    Endpoint: POST /thirdPartyServices/zscaler/ipslaSetting

    Parameters:
        enableIpslaRuleOrchestration (boolean, optional): Enable IP SLA setting for the service

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLASETTING
    data = {}
    if enableIpslaRuleOrchestration is not None:
        data["enableIpslaRuleOrchestration"] = enableIpslaRuleOrchestration

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_calculated_zscaler(nePk):
    """
    Returns calculated Zscaler locations and sub-locations entries and their gateway options and bandwidth control based on current gateway options configuration

    Endpoint: GET /thirdPartyServices/zscaler/gatewayOptionsAppliance

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_GATEWAYOPTIONSAPPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_tunnel_setting():
    """
    Returns Tunnel Setting for every Interface label.

    Endpoint: GET /thirdPartyServices/zscaler/interfaceTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_posts_interfacetunnelsetting():
    """
    Posts InterfaceTunnelSetting for every interface label.

    Endpoint: POST /thirdPartyServices/zscaler/interfaceTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_zscaler_location():
    """
    Returns Zscaler Location and Sub-Location gateway options and bandwidth control configuration

    Endpoint: GET /thirdPartyServices/zscaler/locationConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_zscaler_location():
    """
    Update Zscaler Location and Sub-Location gateway options and bandwidth control configuration

    Endpoint: POST /thirdPartyServices/zscaler/locationConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_whether_use():
    """
    Returns whether to use current location configuration to controll locations or sub-locations gateway options or bandwidth control

    If it is true, it will also control sub-locations creation, updating and deleting

    Endpoint: GET /thirdPartyServices/zscaler/orchestrateGatewayOptions

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEGATEWAYOPTIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_whether_use(orchestrate):
    """
    Update whether to use current location configuration to controll locations or sub-locations gateway options or bandwidth control

    Endpoint: POST /thirdPartyServices/zscaler/orchestrateGatewayOptions

    Parameters:
        orchestrate (boolean, required): True means orchestrate, false means do not orchestrate

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEGATEWAYOPTIONS
    data = {}
    if orchestrate is not None:
        data["orchestrate"] = orchestrate

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_vpn_location():
    """
    Get all VPN, Location, discovered and configured ZEN override data for one or more appliances

    Endpoint: POST /thirdPartyServices/zscaler/orchestratedList

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEDLIST
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gets_all_zscaler_tunnels_with_ip_sla_s_appliance_response_contains_nepk_labelid_connectionstatus_map_status(nePk):
    """
    Gets all Zscaler Tunnels with IP SLA's status of the appliance. The response contains <nePk_labelId>, <connectionStatus> map.

    Endpoint: GET /thirdPartyServices/zscaler/connectionStatus

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONNECTIONSTATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_pause_zscaler():
    """
    Returns Pause Zscaler Orchestration configuration

    Endpoint: GET /thirdPartyServices/zscaler/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_pause_zscaler(paused):
    """
    update pause Zscaler Orchestration configuration

    Endpoint: POST /thirdPartyServices/zscaler/pauseOrchestration

    Parameters:
        paused (boolean, required): boolean flag to set pause zscaler orchestration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_PAUSEORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_time_gap():
    """
    Return time gap in seconds between two times of downloading locations and sub-locations from Zscaler Internet Access portal

    By default this value is 600 (10 minutes)

    Endpoint: GET /thirdPartyServices/zscaler/pollingInterval

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_POLLINGINTERVAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_returns_zscaler_task_manager_for_all_appliances_this_api_is_used_only_for_debugging_if_any_appliance_is_not_getting_zscaler_orchestrated_status(filter=None):
    """
    Returns Zscaler Task Manager status for all the appliances. This API is used only for debugging if any appliance is not getting Zscaler orchestrated.

    Endpoint: GET /thirdPartyServices/zscaler/zscalerTaskStatus

    Parameters:
        filter (string, optional): Filter enums are QUEUED,IN_PROGRESS,BEING_PAUSED,PAUSED.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ZSCALERTASKSTATUS
    query_params = []
    if filter is not None:
        query_params.append(f"filter={filter}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def delete_user_zen(nePk, labelId):
    """
    Delete user configured ZEN override data

    Endpoint: DELETE /thirdPartyServices/zscaler/remoteEndpointException

    Parameters:
        nePk (string, required): appliance id
        labelId (integer, required): Interface Label Id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_update(nePk, labelId, ip1, ip2):
    """
    Add/Update user configured ZEN override data

    Endpoint: POST /thirdPartyServices/zscaler/remoteEndpointException

    Parameters:
        nePk (string, required): appliance id
        labelId (integer, required): Interface Label Id
        ip1 (string, required): Primary IPv4 address
        ip2 (string, required): Secondary IPv4 address

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if ip1 is not None:
        data["ip1"] = ip1
    if ip2 is not None:
        data["ip2"] = ip2

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_user_zen():
    """
    Returns all user configured ZEN Override data

    Endpoint: GET /thirdPartyServices/zscaler/remoteEndpointException

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_subscription():
    """
    Delete Subscription

    Make sure to deselect Zscaler Policies in Business Intent Overlay first and wait until all Zscaler config has been deleted

    Endpoint: DELETE /thirdPartyServices/zscaler/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_zscaler_subscription():
    """
    Returns Zscaler subscription

    Endpoint: GET /thirdPartyServices/zscaler/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(cloud, domain, partnerKey, username, password=None, subCloudId=None):
    """
    Add/Update Subscription

    Endpoint: POST /thirdPartyServices/zscaler/subscription

    Parameters:
        cloud (string, required): Zscaler Cloud. e.g. 'admin.zscalerthree.net'
        domain (string, required): Domain to use for VPN credentials
        partnerKey (string, required): Zscaler Third Party Key for Ecorg.
        password (string, optional): Zscaler Third Party Admin User Password. Required for the first time or if you want to change password
        subCloudId (string, optional): Zscaler SubCloud id
        username (string, required): Zscaler Third Party Admin Username. e.g. '<redacted-email>'

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION
    data = {}
    if cloud is not None:
        data["cloud"] = cloud
    if domain is not None:
        data["domain"] = domain
    if partnerKey is not None:
        data["partnerKey"] = partnerKey
    if password is not None:
        data["password"] = password
    if subCloudId is not None:
        data["subCloudId"] = subCloudId
    if username is not None:
        data["username"] = username

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_standard_timezone():
    """
    Returns Standard Timezone to Zscaler timezones

    Endpoint: GET /thirdPartyServices/zscaler/timezones

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_TIMEZONES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_standard():
    """
    Posts Standard Timezone to Zscaler time zone. Use | as separator to add more mappings.

    Endpoint: POST /thirdPartyServices/zscaler/timezones

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_TIMEZONES
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def gets_zscaler(nePk=None):
    """
    Gets Zscaler VPN location of the appliance.

    Endpoint: GET /thirdPartyServices/zscaler/zdxVpnLocations

    Parameters:
        nePk (string, optional): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ZDXVPNLOCATIONS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_axis():
    """
    Returns Appliance to Axis association

    Endpoint: GET /thirdPartyServices/axis/applianceAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_ASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance(enabled=None):
    """
    Posts Appliance to Axis association

    Endpoint: POST /thirdPartyServices/axis/applianceAssociation

    Parameters:
        enabled (array, optional): An array of appliance IDs (nePks), priority and lastUpdatedTime of appliances associated to the Axis.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_ASSOCIATION
    data = {}
    if enabled is not None:
        data["enabled"] = enabled

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_returns_axis_connectivity_status():
    """
    Returns Axis connectivity status

    Endpoint: GET /thirdPartyServices/axis/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_recommend_tunnel():
    """
    Returns recommend tunnel setting for Axis

    Endpoint: GET /thirdPartyServices/axis/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AXIS_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ipsla_settings():
    """
    Returns IPSLA settings for Axis

    Endpoint: GET /thirdPartyServices/axis/ipslaRuleDestination

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLARULER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_posts_ipsla(sourceInterface=None, type=None, destination=None, proxyAddress=None, proxyPort=None, userAgent=None, httpTimeout=None, keepAliveInterval=None, upThreshold=None, downThreshold=None, interval=None, samplingWindow=None, upLoss=None, downLoss=None, upLatency=None, downLatency=None, metricCombination=None, routeLabelId=None):
    """
    Posts IPSLA Settings for Axis.

    Endpoint: POST /thirdPartyServices/axis/ipslaRuleDestination

    Parameters:
        sourceInterface (string, optional): sourceInterface
        type (string, optional): default to ip-monitor
        destination (string, optional): Destination address
        proxyAddress (string, optional): Proxy Address
        proxyPort (integer, optional): Proxy Port
        userAgent (string, optional): UserAgent
        httpTimeout (integer, optional): Http Timeout
        keepAliveInterval (integer, optional): Polling Frequency = 1
        upThreshold (integer, optional): Up Threshold = 3
        downThreshold (integer, optional): Down Threshold = 30
        interval (integer, optional): Interval = 30
        samplingWindow (integer, optional): Rolling average window for Loss and Latency
        upLoss (integer, optional): UP Loss
        downLoss (integer, optional): Down Loss
        upLatency (integer, optional): Up Latency
        downLatency (integer, optional): Down Latency
        metricCombination (string, optional): Loss OR Latency, Loss AND Latency
        routeLabelId (integer, optional): Route label id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLARULER
    data = {}
    if sourceInterface is not None:
        data["sourceInterface"] = sourceInterface
    if type is not None:
        data["type"] = type
    if destination is not None:
        data["destination"] = destination
    if proxyAddress is not None:
        data["proxyAddress"] = proxyAddress
    if proxyPort is not None:
        data["proxyPort"] = proxyPort
    if userAgent is not None:
        data["userAgent"] = userAgent
    if httpTimeout is not None:
        data["httpTimeout"] = httpTimeout
    if keepAliveInterval is not None:
        data["keepAliveInterval"] = keepAliveInterval
    if upThreshold is not None:
        data["upThreshold"] = upThreshold
    if downThreshold is not None:
        data["downThreshold"] = downThreshold
    if interval is not None:
        data["interval"] = interval
    if samplingWindow is not None:
        data["samplingWindow"] = samplingWindow
    if upLoss is not None:
        data["upLoss"] = upLoss
    if downLoss is not None:
        data["downLoss"] = downLoss
    if upLatency is not None:
        data["upLatency"] = upLatency
    if downLatency is not None:
        data["downLatency"] = downLatency
    if metricCombination is not None:
        data["metricCombination"] = metricCombination
    if routeLabelId is not None:
        data["routeLabelId"] = routeLabelId

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def is_axis_ipslaSetting_enabled():
    """
    Enable/Disable IPSLA settings for Axis

    Endpoint: GET /thirdPartyServices/axis/ipslaSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLASETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_axis_ipslaSetting_enable(enableIpslaRuleOrchestration=None):
    """
    Enable/Disable IPSLA Settings for Axis.

    Endpoint: POST /thirdPartyServices/axis/ipslaSetting

    Parameters:
        enableIpslaRuleOrchestration (boolean, optional): Enable IP SLA setting for the service

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLASETTING
    data = {}
    if enableIpslaRuleOrchestration is not None:
        data["enableIpslaRuleOrchestration"] = enableIpslaRuleOrchestration

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_pause_axis():
    """
    Returns Pause Axis Orchestration configuration

    Endpoint: GET /thirdPartyServices/axis/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AXIS_PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_pause_axis(paused):
    """
    update pause Axis Orchestration configuration

    Endpoint: POST /thirdPartyServices/axis/pauseOrchestration

    Parameters:
        paused (boolean, required): boolean flag to set pause zscaler orchestration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_AXIS_PAUSEORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_time_gap():
    """
    Return time gap in seconds between two times of downloading locations and sub-locations from Axis Internet Access portal

    By default this value is 600 (10 minutes)

    Endpoint: GET /thirdPartyServices/axis/pollingInterval

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POLLINGINTERVAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(pollingInterval):
    """
    Add/Update polling interval for Axis.

    Endpoint: POST /thirdPartyServices/axis/pollingInterval

    Parameters:
        pollingInterval (integer, required): Time gap

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POLLINGINTERVAL
    data = {}
    if pollingInterval is not None:
        data["pollingInterval"] = pollingInterval

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_pop(nePk, labelId):
    """
    Delete user configured POP override data

    Endpoint: DELETE /thirdPartyServices/netskope/popOverride

    Parameters:
        nePk (string, required): Appliance id
        labelId (string, required): Interface label ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_GET
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_update(nePk, labelId, pop1, pop2):
    """
    Add/Update user configured POP override data

    Endpoint: POST /thirdPartyServices/axis/popOverride

    Parameters:
        nePk (string, required): appliance id
        labelId (integer, required): Interface Label Id
        pop1 (string, required): Primary IPv4 address or FQDN domain
        pop2 (string, required): Secondary IPv4 address or FQDN domain

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_GET
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if pop1 is not None:
        data["pop1"] = pop1
    if pop2 is not None:
        data["pop2"] = pop2

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_user_pop():
    """
    Returns all user configured POP Override data

    Endpoint: GET /thirdPartyServices/axis/popOverride

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_GET
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_subscription():
    """
    Delete Subscription

    Make sure to deselect Axis Policies in Business Intent Overlay first and wait until all Axis config has been deleted

    Endpoint: DELETE /thirdPartyServices/axis/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_axis_subscription():
    """
    Returns Axis subscription

    Endpoint: GET /thirdPartyServices/axis/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(apiTokenName, apiTokenKey, apiDomainName, fqdnDomainName):
    """
    Add/Update Subscription

    Endpoint: POST /thirdPartyServices/axis/subscription

    Parameters:
        apiTokenName (string, required): Axis api token name
        apiTokenKey (string, required): Axis Third Party Key for Ecorg.
        apiDomainName (string, required): Axis Third Party Domain name. e.g. '<redacted-email>'
        fqdnDomainName (string, required): Axis Third Party FQDN Domain name. e.g. '<redacted-email>'

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION
    data = {}
    if apiTokenName is not None:
        data["apiTokenName"] = apiTokenName
    if apiTokenKey is not None:
        data["apiTokenKey"] = apiTokenKey
    if apiDomainName is not None:
        data["apiDomainName"] = apiDomainName
    if fqdnDomainName is not None:
        data["fqdnDomainName"] = fqdnDomainName

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_axis_configuration():
    """
    Returns Axis configuration, including tunnel setting, selected interface label order

    Endpoint: GET /thirdPartyServices/axis/interfaces

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_INTERFACES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_returns_axis(ids):
    """
    Update Returns Axis configuration, including tunnel setting, selected interface label order

    Endpoint: POST /thirdPartyServices/axis/interfaces

    Parameters:
        ids (array, required): interface label order, e.g [['1', '2'],['3']], the first array element is for primary interfaces, the second arry element in the array is for backup interfaces

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_INTERFACES
    data = {}
    if ids is not None:
        data["ids"] = ids

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_tunnel_settings():
    """
    Get tunnel settings configured to build Axis VPN Connection tunnels.

    Get tunnel settings configured to build Axis VPN Connection tunnels.

    Endpoint: GET /thirdPartyServices/axis/tunnelSettings

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_TUNNELSETTINGS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_tunnel_settings():
    """
    Set tunnel settings configured to build Axis VPN Connection tunnels.

    Set tunnel settings configured to build Axis VPN Connection tunnels.

    Endpoint: POST /thirdPartyServices/axis/tunnelSettings

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_TUNNELSETTINGS
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_vpn_sub():
    """
    Get all VPN, Sub Location, discovered and configured POP override data for one or more appliances

    Endpoint: POST /thirdPartyServices/axis/locations

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_LOCATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_sub_location(id):
    """
    Delete Sub Location

    Endpoint: DELETE /thirdPartyServices/axis/subLocationConfig

    Parameters:
        id (integer, required): id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_axis_sub():
    """
    Returns Axis Sub-Location Data

    Endpoint: GET /thirdPartyServices/axis/subLocationConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update():
    """
    Add/Update Axis Sub-Location configuration

    Endpoint: POST /thirdPartyServices/axis/subLocationConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_subscription():
    """
    Delete Subscription

    Make sure to deselect Netskope Policies in Business Intent Overlay first and wait until all Netskope config has been deleted

    Endpoint: DELETE /thirdPartyServices/netskope/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_netskope_subscription():
    """
    Returns Netskope subscription

    Endpoint: GET /thirdPartyServices/netskope/subscription

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(username, apiToken, domain):
    """
    Add/Update Subscription

    Endpoint: POST /thirdPartyServices/netskope/subscription

    Parameters:
        username (string, required): Netskope Third Party Username. e.g. '<redacted-email>'
        apiToken (string, required): Netskope Third Party API Key.
        domain (string, required): Domain to use for VPN credentials

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION
    data = {}
    if username is not None:
        data["username"] = username
    if apiToken is not None:
        data["apiToken"] = apiToken
    if domain is not None:
        data["domain"] = domain

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_returns_netskope_connectivity_status():
    """
    Returns Netskope connectivity status

    Endpoint: GET /thirdPartyServices/netskope/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_netskope_configuration():
    """
    Returns Netskope configuration, including tunnel setting, selected interface label order

    Endpoint: GET /thirdPartyServices/netskope/interfaces

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_INTERFACES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_returns_netskope(interfaces, locationSetting, tunnelSetting=None):
    """
    Update Returns Netskope configuration, including tunnel setting, selected interface label order

    Endpoint: POST /thirdPartyServices/netskope/interfaces

    Parameters:
        interfaces (array, required): interface label order, e.g [['1', '2'],['3']], the first array element is for primary interfaces, the second arry element in the array is for backup interfaces
        locationSetting (object, required): Zscaler Security setting for location. Currently, Orchestrator does not manager this setting.
        tunnelSetting (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_INTERFACES
    data = {}
    if interfaces is not None:
        data["interfaces"] = interfaces
    if locationSetting is not None:
        data["locationSetting"] = locationSetting
    if tunnelSetting is not None:
        data["tunnelSetting"] = tunnelSetting

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_tunnel_setting():
    """
    Returns Tunnel Setting for every Interface label.

    Endpoint: GET /thirdPartyServices/netskope/interfaceTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_INTERFACE_TUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_posts_interfacetunnelsetting():
    """
    Posts InterfaceTunnelSetting for every interface label.

    Endpoint: POST /thirdPartyServices/netskope/interfaceTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_INTERFACE_TUNNELSETTING
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_recommended_tunnel():
    """
    Returns recommended tunnel setting for Netskope.

    Endpoint: GET /thirdPartyServices/netskope/defaultTunnelSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_DEFAULTTUNNELSETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ipsla_settings():
    """
    Returns IPSLA settings for Netskope

    Endpoint: GET /thirdPartyServices/netskope/ipslaRuleDestination

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLARULER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_posts_ipsla(sourceInterface=None, type=None, destination=None, proxyAddress=None, proxyPort=None, userAgent=None, httpTimeout=None, keepAliveInterval=None, upThreshold=None, downThreshold=None, interval=None, samplingWindow=None, upLoss=None, downLoss=None, upLatency=None, downLatency=None, metricCombination=None, routeLabelId=None):
    """
    Posts IPSLA Settings for Netskope.

    Endpoint: POST /thirdPartyServices/netskope/ipslaRuleDestination

    Parameters:
        sourceInterface (string, optional): sourceInterface
        type (string, optional): default to ip-monitor
        destination (string, optional): Destination address
        proxyAddress (string, optional): Proxy Address
        proxyPort (integer, optional): Proxy Port
        userAgent (string, optional): UserAgent
        httpTimeout (integer, optional): Http Timeout
        keepAliveInterval (integer, optional): Polling Frequency = 1
        upThreshold (integer, optional): Up Threshold = 3
        downThreshold (integer, optional): Down Threshold = 30
        interval (integer, optional): Interval = 30
        samplingWindow (integer, optional): Rolling average window for Loss and Latency
        upLoss (integer, optional): UP Loss
        downLoss (integer, optional): Down Loss
        upLatency (integer, optional): Up Latency
        downLatency (integer, optional): Down Latency
        metricCombination (string, optional): Loss OR Latency, Loss AND Latency
        routeLabelId (integer, optional): Route label id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLARULER
    data = {}
    if sourceInterface is not None:
        data["sourceInterface"] = sourceInterface
    if type is not None:
        data["type"] = type
    if destination is not None:
        data["destination"] = destination
    if proxyAddress is not None:
        data["proxyAddress"] = proxyAddress
    if proxyPort is not None:
        data["proxyPort"] = proxyPort
    if userAgent is not None:
        data["userAgent"] = userAgent
    if httpTimeout is not None:
        data["httpTimeout"] = httpTimeout
    if keepAliveInterval is not None:
        data["keepAliveInterval"] = keepAliveInterval
    if upThreshold is not None:
        data["upThreshold"] = upThreshold
    if downThreshold is not None:
        data["downThreshold"] = downThreshold
    if interval is not None:
        data["interval"] = interval
    if samplingWindow is not None:
        data["samplingWindow"] = samplingWindow
    if upLoss is not None:
        data["upLoss"] = upLoss
    if downLoss is not None:
        data["downLoss"] = downLoss
    if upLatency is not None:
        data["upLatency"] = upLatency
    if downLatency is not None:
        data["downLatency"] = downLatency
    if metricCombination is not None:
        data["metricCombination"] = metricCombination
    if routeLabelId is not None:
        data["routeLabelId"] = routeLabelId

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def is_netskope_ipslaSetting_enabled():
    """
    Enable/Disable IPSLA settings for Netskope

    Endpoint: GET /thirdPartyServices/netskope/ipslaSetting

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLASETTING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def set_netskope_ipslaSetting_enable(enableIpslaRuleOrchestration=None):
    """
    Enable/Disable IPSLA Settings for Netskope.

    Endpoint: POST /thirdPartyServices/netskope/ipslaSetting

    Parameters:
        enableIpslaRuleOrchestration (boolean, optional): Enable IP SLA setting for the service

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLASETTING
    data = {}
    if enableIpslaRuleOrchestration is not None:
        data["enableIpslaRuleOrchestration"] = enableIpslaRuleOrchestration

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_netskope():
    """
    Returns Appliance to Netskope association

    Endpoint: GET /thirdPartyServices/netskope/applianceAssociation

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_ASSOCIATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_posts_appliance(enabled=None):
    """
    Posts Appliance to Netskope association

    Endpoint: POST /thirdPartyServices/netskope/applianceAssociation

    Parameters:
        enabled (array, optional): An array of appliance IDs (nePks) of appliances associated to the Netskope.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_ASSOCIATION
    data = {}
    if enabled is not None:
        data["enabled"] = enabled

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gets_all_netskope_tunnels_with_ip_sla_s_appliance_response_contains_nepk_labelid_connectionstatus_map_status(nePk):
    """
    Gets all Netskope Tunnels with IP SLA's status of the appliance. The response contains <nePk_labelId>, <connectionStatus> map.

    Endpoint: GET /thirdPartyServices/netskope/connectionStatus

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_CONNECTIONSTATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_location_data():
    """
    Get all Location data for one or more appliances

    Endpoint: POST /thirdPartyServices/netskope/orchestratedList

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_ORCHESTRATEDLIST
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_pause_netskope():
    """
    Returns Pause Netskope Orchestration configuration

    Endpoint: GET /thirdPartyServices/netskope/pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_pause_netskope(paused):
    """
    update pause Netskope Orchestration configuration

    Endpoint: POST /thirdPartyServices/netskope/pauseOrchestration

    Parameters:
        paused (boolean, required): Indicates whether Netskope orchestration is paused. e.g., true or false.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_PAUSEORCHESTRATION
    data = {}
    if paused is not None:
        data["paused"] = paused

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_time_gap():
    """
    Return time gap in seconds between two times of downloading locations from Netskope Internet Access portal

    By default this value is 600 (10 minutes)

    Endpoint: GET /thirdPartyServices/netskope/pollingInterval

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_POLLINGINTERVAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_returns_netskope_task_manager_for_all_appliances_this_api_is_used_only_for_debugging_if_any_appliance_is_not_getting_netskope_orchestrated_status(filter=None):
    """
    Returns Netskope Task Manager status for all the appliances. This API is used only for debugging if any appliance is not getting Netskope orchestrated.

    Endpoint: GET /thirdPartyServices/netskope/netskopeTaskStatus

    Parameters:
        filter (string, optional): Filter enums are QUEUED,IN_PROGRESS,BEING_PAUSED,PAUSED.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_NETSKOPETASKSTATUS
    query_params = []
    if filter is not None:
        query_params.append(f"filter={filter}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_pop_override():
    """
    Get POP override configuration

    Endpoint: GET /thirdPartyServices/netskope/popOverride

    Expected Response Codes:
        200: Returns POP override configuration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_POPOVERRIDE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update(nePk, labelId, pop1, pop2):
    """
    Add/Update user configured POP override data

    Endpoint: POST /thirdPartyServices/netskope/popOverride

    Parameters:
        nePk (string, required): appliance id
        labelId (string, required): Interface label ID
        pop1 (string, required): Primary IPv4 address or FQDN domain
        pop2 (string, required): Secondary IPv4 address or FQDN domain

    Expected Response Codes:
        200: Successfully updated POP override
        400: Invalid request parameters

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_POPOVERRIDE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if pop1 is not None:
        data["pop1"] = pop1
    if pop2 is not None:
        data["pop2"] = pop2

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_pop(nePk, labelId):
    """
    Delete user configured POP override data

    Endpoint: DELETE /thirdPartyServices/netskope/popOverride

    Parameters:
        nePk (string, required): Appliance id
        labelId (string, required): Interface label ID

    Expected Response Codes:
        200: Successfully deleted POP override
        400: Invalid request parameters

    Returns:
        Response data and status code
    """
    url = GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_POPOVERRIDE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

