"""
REST API functions for gcpclouddeployment

This module provides functions to interact with the Gcpclouddeployment REST API endpoints.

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


def add_gcp_account(comment, key, project):
    """
    Add gcp account for deployment

    Endpoint: POST /cloudDeployment/gcp/accounts

    Parameters:
        comment (string, required): gcp account comment
        key (string, required): gcp service account key in json format
        project (string, required): gcp project id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_ACCOUNTS
    data = {}
    if comment is not None:
        data["comment"] = comment
    if key is not None:
        data["key"] = key
    if project is not None:
        data["project"] = project

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_gcp_account(id):
    """
    Delete gcp account by id

    Endpoint: DELETE /cloudDeployment/gcp/accounts

    Parameters:
        id (string, required): Orchestrator assigned gcp account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_single_gcp(id=None):
    """
    Get single gcp account by id

    Endpoint: GET /cloudDeployment/gcp/accounts

    Parameters:
        id (string, optional): Orchestrator assigned gcp account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_gcp_account(id, comment, key, project):
    """
    Update gcp account

    Endpoint: PUT /cloudDeployment/gcp/accounts

    Parameters:
        id (string, required): Orchestrator assigned gcp id
        comment (string, required): gcp account comment
        key (string, required): gcp service account key in json format
        project (string, required): gcp project id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment
    if key is not None:
        data["key"] = key
    if project is not None:
        data["project"] = project

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def update_gcp_instance(deploymentId, instanceId, comment=None):
    """
    Update gcp instance comment

    Endpoint: PUT /cloudDeployment/gcp/edgeconnects/instance

    Parameters:
        deploymentId (number, required): Orchestrator assigned deployment id
        instanceId (string, required): Orchestrator assigned instance id
        comment (string, optional): deployment comment

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_INSTANCE
    query_params = []
    if deploymentId is not None:
        query_params.append(f"deploymentId={deploymentId}")
    if instanceId is not None:
        query_params.append(f"instanceId={instanceId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if comment is not None:
        data["comment"] = comment

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def add_instance_s(id, gcpInstanceType, gcpRegion, gcpZone, automateConfigDone=None, bandwidth=None, index=None, lan0MacAddress=None, lan0PrivateIp=None, lan0Subnet=None, mgmt0MacAddress=None, mgmt0PrivateIp=None, mgmt0PublicIp=None, mgmt0Subnet=None, status=None, tag=None, toBeTerminated=None, wan0MacAddress=None, wan0PrivateIp=None, wan0PublicIp=None, wan0Subnet=None):
    """
    Add instance(s) in an existing deployment

    Endpoint: POST /cloudDeployment/gcp/edgeconnects/instance

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        automateConfigDone (boolean, optional): marker for auto configured deployment done
        bandwidth (number, optional): Expected bandwidth on appliance in Kbps
        gcpInstanceType (string, required): gcp instance type
        gcpRegion (string, required): gcp region which appliance will be deployed in
        gcpZone (string, required): gcp zone which appliance will be deployed in
        index (string, optional): Orchestrator assigned instance uuid
        lan0MacAddress (string, optional): gcp assigned lan0 interface MAC address
        lan0PrivateIp (string, optional): gcp assigned lan0 interface private ip
        lan0Subnet (string, optional): Orchestrator assigned lan0 interface subnet
        mgmt0MacAddress (string, optional): gcp assigned mgmt0 interface MAC address
        mgmt0PrivateIp (string, optional): gcp assigned mgmt0 interface private ip
        mgmt0PublicIp (string, optional): gcp assigned mgmt0 interface public ip
        mgmt0Subnet (string, optional): Orchestrator assigned mgmt0 interface subnet
        status (string, optional): instance status
        tag (string, optional): Unique tag of appliance, only alphanumerical letters and '-' are allowed in appliance tag, max length is 25
        toBeTerminated (boolean, optional): marker fof instance termination
        wan0MacAddress (string, optional): gcp assigned wan0 interface MAC address
        wan0PrivateIp (string, optional): gcp assigned wan0 interface private ip
        wan0PublicIp (string, optional): gcp assigned wan0 interface public ip
        wan0Subnet (string, optional): Orchestrator assigned wan0 interface subnet

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_INSTANCE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if automateConfigDone is not None:
        data["automateConfigDone"] = automateConfigDone
    if bandwidth is not None:
        data["bandwidth"] = bandwidth
    if gcpInstanceType is not None:
        data["gcpInstanceType"] = gcpInstanceType
    if gcpRegion is not None:
        data["gcpRegion"] = gcpRegion
    if gcpZone is not None:
        data["gcpZone"] = gcpZone
    if index is not None:
        data["index"] = index
    if lan0MacAddress is not None:
        data["lan0MacAddress"] = lan0MacAddress
    if lan0PrivateIp is not None:
        data["lan0PrivateIp"] = lan0PrivateIp
    if lan0Subnet is not None:
        data["lan0Subnet"] = lan0Subnet
    if mgmt0MacAddress is not None:
        data["mgmt0MacAddress"] = mgmt0MacAddress
    if mgmt0PrivateIp is not None:
        data["mgmt0PrivateIp"] = mgmt0PrivateIp
    if mgmt0PublicIp is not None:
        data["mgmt0PublicIp"] = mgmt0PublicIp
    if mgmt0Subnet is not None:
        data["mgmt0Subnet"] = mgmt0Subnet
    if status is not None:
        data["status"] = status
    if tag is not None:
        data["tag"] = tag
    if toBeTerminated is not None:
        data["toBeTerminated"] = toBeTerminated
    if wan0MacAddress is not None:
        data["wan0MacAddress"] = wan0MacAddress
    if wan0PrivateIp is not None:
        data["wan0PrivateIp"] = wan0PrivateIp
    if wan0PublicIp is not None:
        data["wan0PublicIp"] = wan0PublicIp
    if wan0Subnet is not None:
        data["wan0Subnet"] = wan0Subnet

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_destroy_deployed(id):
    """
    Destroy deployed appliance

    Endpoint: DELETE /cloudDeployment/gcp/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_INSTANCE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_deploy_cloud(accountId, bandwidth, boost, id, name, numInstances, provider, sshPublicKey, virtualNetworkCidr, comment=None, gcpTags=None, instances=None):
    """
    Deploy Cloud Hub(s) in GCP

    Endpoint: POST /cloudDeployment/gcp/edgeconnects

    Parameters:
        accountId (string, required): ID of a registered gcp account on orchestrator which will be used to deploy appliances instances
        bandwidth (string, required): Expected bandwidth on appliance
        boost (boolean, required): Add capability to support Wan Optimization (i.e. boost) on appliance
        comment (string, optional): A short description of the deployment
        gcpTags (string, optional): gcp resource tags, must be a comma separated key-value pairs, e.g. tagName1=tagValue1,tagName2=tagValue2
        id (number, required): Orchestrator assigned deployment id
        instances (array, optional): Per appliance configurations
        name (string, required): Unique name of deployment, only alphanumerical letters and '-' are allowed in name, max length is 20
        numInstances (number, required): Number of appliances will be deployed
        provider (string, required): Cloud provider name
        sshPublicKey (string, required): SSH key in openssh format
        virtualNetworkCidr (string, required): gcp virtual network CIDR in which appliance will be deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS
    data = {}
    if accountId is not None:
        data["accountId"] = accountId
    if bandwidth is not None:
        data["bandwidth"] = bandwidth
    if boost is not None:
        data["boost"] = boost
    if comment is not None:
        data["comment"] = comment
    if gcpTags is not None:
        data["gcpTags"] = gcpTags
    if id is not None:
        data["id"] = id
    if instances is not None:
        data["instances"] = instances
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if provider is not None:
        data["provider"] = provider
    if sshPublicKey is not None:
        data["sshPublicKey"] = sshPublicKey
    if virtualNetworkCidr is not None:
        data["virtualNetworkCidr"] = virtualNetworkCidr

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def update_comment_deployment(id, comment=None):
    """
    Update comment of a deployment

    Endpoint: PUT /cloudDeployment/gcp/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS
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
def delete_destroy_deployed(id):
    """
    Destroy deployed appliances by deployment

    Endpoint: DELETE /cloudDeployment/gcp/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gcp_cloud(id):
    """
    Get GCP Cloud Hub deployment config by id

    Endpoint: GET /cloudDeployment/gcp/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_gcp_cloud(id):
    """
    Get GCP Cloud Hub deployment log

    Endpoint: GET /cloudDeployment/gcp/edgeconnects/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gcp_cloud(id):
    """
    Get gcp Cloud Hub deployment cloud resources info

    Endpoint: GET /cloudDeployment/gcp/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_gcp_cloud_hub_deployment_status(id):
    """
    Get gcp Cloud Hub deployment status

    Endpoint: GET /cloudDeployment/gcp/edgeconnects/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_GCP_EDGECONNECTS_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
