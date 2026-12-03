"""
REST API functions for azureclouddeployment

This module provides functions to interact with the Azureclouddeployment REST API endpoints.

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


def add_azure_account():
    """
    Add Azure account for deployment

    Endpoint: POST /cloudDeployment/azure/accounts

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ACCOUNTS
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_azure_subscription(id):
    """
    Delete Azure subscription by id

    Endpoint: DELETE /cloudDeployment/azure/accounts

    Parameters:
        id (string, required): Orchestrator assigned Azure subscription id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_single_azure(id=None):
    """
    Get single Azure subscription by id

    Endpoint: GET /cloudDeployment/azure/accounts

    Parameters:
        id (string, optional): Orchestrator assigned Azure subscription id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_azure_subscription(id, clientId, clientSecret, id, name, subscriptionId, tenantId):
    """
    Update Azure subscription

    Endpoint: PUT /cloudDeployment/azure/accounts

    Parameters:
        id (string, required): Orchestrator assigned Azure subscription id
        clientId (string, required): Azure client id
        clientSecret (string, required): Azure client secret
        id (string, required): Orchestrator assigned Azure account id
        name (string, required): Azure account name
        subscriptionId (string, required): Azure subscription id
        tenantId (string, required): Azure tenant id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if clientId is not None:
        data["clientId"] = clientId
    if clientSecret is not None:
        data["clientSecret"] = clientSecret
    if id is not None:
        data["id"] = id
    if name is not None:
        data["name"] = name
    if subscriptionId is not None:
        data["subscriptionId"] = subscriptionId
    if tenantId is not None:
        data["tenantId"] = tenantId

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def add_deploy_cloud(accountId, provider, name, resourceGroup, region, virtualHubId, edgeConnectRelease, scaleUnit, edgeConnectASN, sshPublicKey, id=None, numInstances=None, comment=None, virtualNetwork=None, managedResourceGroupId=None, instances=None):
    """
    Deploy Cloud Hub(s) in Azure

    Endpoint: POST /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (integer, optional): Orchestrator assigned deployment id
        accountId (string, required): ID of the azure account
        provider (string, required): Cloud provider, value must be 'azure_nva'
        name (string, required): Name of the deployment
        numInstances (integer, optional): number of instance deployed
        comment (string, optional): User comment
        resourceGroup (string, required): Azure resource group name
        region (string, required): Azure region code
        virtualHubId (string, required): ID of Azure virtual wan hub in which appliances will be deployed
        virtualNetwork (string, optional): Azure virtual wan hub virtual network CIDR
        edgeConnectRelease (string, required): Appliance release
        scaleUnit (integer, required): Scale unit for deployment
        edgeConnectASN (integer, required): EdgeConnect ASN
        sshPublicKey (string, required): EdgeConnect ssh public key
        managedResourceGroupId (string, optional): Azure managed resource group ID for the deployment
        instances (array, optional): EdgeConnect instance information

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS
    data = {}
    if id is not None:
        data["id"] = id
    if accountId is not None:
        data["accountId"] = accountId
    if provider is not None:
        data["provider"] = provider
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if comment is not None:
        data["comment"] = comment
    if resourceGroup is not None:
        data["resourceGroup"] = resourceGroup
    if region is not None:
        data["region"] = region
    if virtualHubId is not None:
        data["virtualHubId"] = virtualHubId
    if virtualNetwork is not None:
        data["virtualNetwork"] = virtualNetwork
    if edgeConnectRelease is not None:
        data["edgeConnectRelease"] = edgeConnectRelease
    if scaleUnit is not None:
        data["scaleUnit"] = scaleUnit
    if edgeConnectASN is not None:
        data["edgeConnectASN"] = edgeConnectASN
    if sshPublicKey is not None:
        data["sshPublicKey"] = sshPublicKey
    if managedResourceGroupId is not None:
        data["managedResourceGroupId"] = managedResourceGroupId
    if instances is not None:
        data["instances"] = instances

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_destroy_deployed(id):
    """
    Destroy deployed appliances by deployment id

    Endpoint: DELETE /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_azure_cloud(id):
    """
    Get Azure Cloud Hub deployment config by id

    Endpoint: GET /cloudDeployment/azure/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_comment_deployment(id, comment=None):
    """
    Update comment of a deployment

    Endpoint: PUT /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def add_instance_azure(id, availabilityZone=None, tag=None):
    """
    add instance in an existing azure cloud deployment

    Endpoint: POST /cloudDeployment/azure/edgeconnects/instance

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        availabilityZone (string, optional): availabilityZone
        tag (string, optional): appliance tag

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_INSTANCE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if availabilityZone is not None:
        data["availabilityZone"] = availabilityZone
    if tag is not None:
        data["tag"] = tag

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_azure_cloud(id):
    """
    Get Azure Cloud Hub deployment log

    Endpoint: GET /cloudDeployment/azure/edgeconnects/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_azure_cloud(id):
    """
    Get Azure Cloud Hub deployment cloud resources info

    Endpoint: GET /cloudDeployment/azure/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_azure_cloud_hub_deployment_status(id):
    """
    Get Azure Cloud Hub deployment status

    Endpoint: GET /cloudDeployment/azure/edgeconnects/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_deploy_azure(accountId, provider, name, resourceGroup, region, vnetName, id=None, numInstances=None, comment=None, subnetId=None, subnetIpMask=None, publicIpAddress=None, asn=None, virtualRouterIps=None):
    """
    Deploy Azure load balancer

    Endpoint: POST /cloudDeployment/azure/route-server

    Parameters:
        id (integer, optional): Orchestrator assigned deployment id
        accountId (string, required): ID of the azure account
        provider (string, required): Cloud provider, value must be 'azure_route_server'
        name (string, required): Name of the deployment
        numInstances (integer, optional): number of instance deployed
        comment (string, optional): User comment
        resourceGroup (string, required): Azure resource group name
        region (string, required): Azure region code
        subnetId (string, optional): Azure subnet id in which route server will be deployed, required when deploying inside an existing subnet
        vnetName (string, required): Azure virtual network name in which route server will be deployed
        subnetIpMask (string, optional): A CIDR block for creating a new subnet, required when deploying route server in a newly created subnet
        publicIpAddress (string, optional): Azure route server public IP address
        asn (string, optional): Azure route server ASN
        virtualRouterIps (array, optional): Azure virtual router IP addresses

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER
    data = {}
    if id is not None:
        data["id"] = id
    if accountId is not None:
        data["accountId"] = accountId
    if provider is not None:
        data["provider"] = provider
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if comment is not None:
        data["comment"] = comment
    if resourceGroup is not None:
        data["resourceGroup"] = resourceGroup
    if region is not None:
        data["region"] = region
    if subnetId is not None:
        data["subnetId"] = subnetId
    if vnetName is not None:
        data["vnetName"] = vnetName
    if subnetIpMask is not None:
        data["subnetIpMask"] = subnetIpMask
    if publicIpAddress is not None:
        data["publicIpAddress"] = publicIpAddress
    if asn is not None:
        data["asn"] = asn
    if virtualRouterIps is not None:
        data["virtualRouterIps"] = virtualRouterIps

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_destroy_deployed(id):
    """
    Destroy deployed load balancer in Azure

    Endpoint: DELETE /cloudDeployment/azure/load-balancer

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_azure_load(id=None):
    """
    Get Azure load balancer deployment config by id

    Endpoint: GET /cloudDeployment/azure/load-balancer

    Parameters:
        id (number, optional): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_comment_deployment(id, comment=None):
    """
    Update comment of a deployment

    Endpoint: PUT /cloudDeployment/azure/load-balancer

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment

    response = putGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_deployment_log(id):
    """
    Get deployment log for Azure load balancer

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_resources_azure(id):
    """
    Get resources for Azure load balancer

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_deployment_for_azure_load_balancer_status(id):
    """
    Get deployment status for Azure load balancer

    Endpoint: GET /cloudDeployment/azure/load-balancer/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_deploy_azure(accountId, provider, name, resourceGroup, region, vnetName, id=None, numInstances=None, comment=None, subnetId=None, subnetIpMask=None, publicIpAddress=None, asn=None, virtualRouterIps=None):
    """
    Deploy Azure route server

    Endpoint: POST /cloudDeployment/azure/route-server

    Parameters:
        id (integer, optional): Orchestrator assigned deployment id
        accountId (string, required): ID of the azure account
        provider (string, required): Cloud provider, value must be 'azure_route_server'
        name (string, required): Name of the deployment
        numInstances (integer, optional): number of instance deployed
        comment (string, optional): User comment
        resourceGroup (string, required): Azure resource group name
        region (string, required): Azure region code
        subnetId (string, optional): Azure subnet id in which route server will be deployed, required when deploying inside an existing subnet
        vnetName (string, required): Azure virtual network name in which route server will be deployed
        subnetIpMask (string, optional): A CIDR block for creating a new subnet, required when deploying route server in a newly created subnet
        publicIpAddress (string, optional): Azure route server public IP address
        asn (string, optional): Azure route server ASN
        virtualRouterIps (array, optional): Azure virtual router IP addresses

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER
    data = {}
    if id is not None:
        data["id"] = id
    if accountId is not None:
        data["accountId"] = accountId
    if provider is not None:
        data["provider"] = provider
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if comment is not None:
        data["comment"] = comment
    if resourceGroup is not None:
        data["resourceGroup"] = resourceGroup
    if region is not None:
        data["region"] = region
    if subnetId is not None:
        data["subnetId"] = subnetId
    if vnetName is not None:
        data["vnetName"] = vnetName
    if subnetIpMask is not None:
        data["subnetIpMask"] = subnetIpMask
    if publicIpAddress is not None:
        data["publicIpAddress"] = publicIpAddress
    if asn is not None:
        data["asn"] = asn
    if virtualRouterIps is not None:
        data["virtualRouterIps"] = virtualRouterIps

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_destroy_deployed(id):
    """
    Destroy deployed route server in Azure

    Endpoint: DELETE /cloudDeployment/azure/route-server

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_azure_route(id=None):
    """
    Get Azure route server deployment config by id

    Endpoint: GET /cloudDeployment/azure/route-server

    Parameters:
        id (number, optional): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_comment_deployment(id, comment=None):
    """
    Update comment of a deployment

    Endpoint: PUT /cloudDeployment/azure/route-server

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment

    response = putGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_deployment_log(id):
    """
    Get deployment log for Azure route server

    Endpoint: GET /cloudDeployment/azure/route-server/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_resources_azure(id):
    """
    Get resources for Azure route server

    Endpoint: GET /cloudDeployment/azure/route-server/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_deployment_for_azure_route_server_status(id):
    """
    Get deployment status for Azure route server

    Endpoint: GET /cloudDeployment/azure/route-server/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_deploy_cloud(accountId, provider, name, resourceGroup, region, virtualHubId, edgeConnectRelease, scaleUnit, edgeConnectASN, sshPublicKey, id=None, numInstances=None, comment=None, virtualNetwork=None, managedResourceGroupId=None, instances=None):
    """
    Deploy Cloud Hubs in Azure virtual WAN hub

    Endpoint: POST /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (integer, optional): Orchestrator assigned deployment id
        accountId (string, required): ID of the azure account
        provider (string, required): Cloud provider, value must be 'azure_nva'
        name (string, required): Name of the deployment
        numInstances (integer, optional): number of instance deployed
        comment (string, optional): User comment
        resourceGroup (string, required): Azure resource group name
        region (string, required): Azure region code
        virtualHubId (string, required): ID of Azure virtual wan hub in which appliances will be deployed
        virtualNetwork (string, optional): Azure virtual wan hub virtual network CIDR
        edgeConnectRelease (string, required): Appliance release
        scaleUnit (integer, required): Scale unit for deployment
        edgeConnectASN (integer, required): EdgeConnect ASN
        sshPublicKey (string, required): EdgeConnect ssh public key
        managedResourceGroupId (string, optional): Azure managed resource group ID for the deployment
        instances (array, optional): EdgeConnect instance information

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS
    data = {}
    if id is not None:
        data["id"] = id
    if accountId is not None:
        data["accountId"] = accountId
    if provider is not None:
        data["provider"] = provider
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if comment is not None:
        data["comment"] = comment
    if resourceGroup is not None:
        data["resourceGroup"] = resourceGroup
    if region is not None:
        data["region"] = region
    if virtualHubId is not None:
        data["virtualHubId"] = virtualHubId
    if virtualNetwork is not None:
        data["virtualNetwork"] = virtualNetwork
    if edgeConnectRelease is not None:
        data["edgeConnectRelease"] = edgeConnectRelease
    if scaleUnit is not None:
        data["scaleUnit"] = scaleUnit
    if edgeConnectASN is not None:
        data["edgeConnectASN"] = edgeConnectASN
    if sshPublicKey is not None:
        data["sshPublicKey"] = sshPublicKey
    if managedResourceGroupId is not None:
        data["managedResourceGroupId"] = managedResourceGroupId
    if instances is not None:
        data["instances"] = instances

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_destroy_deployed(id):
    """
    Destroy deployed appliances in Azure virtual WAN hub by deployment id

    Endpoint: DELETE /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_azure_nva(id=None):
    """
    Get Azure NVA deployment config by id

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (number, optional): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_comment_deployment(id, comment=None):
    """
    Update comment of a deployment

    Endpoint: PUT /cloudDeployment/azure-nva/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment

    response = putGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_deployment_log(id):
    """
    Get deployment log for Azure cloud Hub in virtual WAN

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_resources_azure(id):
    """
    Get resources for Azure cloud Hub in virtual WAN

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_deployment_for_azure_cloud_hubs_in_virtual_wan_hub_status(id):
    """
    Get deployment status for Azure cloud hubs in virtual WAN hub

    Endpoint: GET /cloudDeployment/azure-nva/edgeconnects/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
