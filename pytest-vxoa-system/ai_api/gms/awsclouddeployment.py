"""
REST API functions for awsclouddeployment

This module provides functions to interact with the Awsclouddeployment REST API endpoints.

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


def add_aws_account(accessKey, id, name, secretKey):
    """
    Add AWS account for deployment

    Endpoint: POST /cloudDeployment/aws/accounts

    Parameters:
        accessKey (string, required): AWS account access key
        id (string, required): Orchestrator assigned AWS account id
        name (string, required): AWS account name
        secretKey (string, required): AWS account secret key

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_ACCOUNTS
    data = {}
    if accessKey is not None:
        data["accessKey"] = accessKey
    if id is not None:
        data["id"] = id
    if name is not None:
        data["name"] = name
    if secretKey is not None:
        data["secretKey"] = secretKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_aws_account(id):
    """
    Delete AWS account by id

    Endpoint: DELETE /cloudDeployment/aws/accounts

    Parameters:
        id (string, required): Orchestrator assigned AWS account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_aws_account(id=None):
    """
    Get AWS account

    Endpoint: GET /cloudDeployment/aws/accounts

    Parameters:
        id (string, optional): Orchestrator assigned AWS account id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_aws_account(id, accessKey, id, name, secretKey):
    """
    Update AWS account

    Endpoint: PUT /cloudDeployment/aws/accounts

    Parameters:
        id (string, required): Orchestrator assigned AWS account id
        accessKey (string, required): AWS account access key
        id (string, required): Orchestrator assigned AWS account id
        name (string, required): AWS account name
        secretKey (string, required): AWS account secret key

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_ACCOUNTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if accessKey is not None:
        data["accessKey"] = accessKey
    if id is not None:
        data["id"] = id
    if name is not None:
        data["name"] = name
    if secretKey is not None:
        data["secretKey"] = secretKey

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def add_deploy_cloud(accountId, bandwidth, boost, id, instanceType, name, numInstances, provider, region, sshKeyName, vpcCidr, amiId=None, awsTags=None, comment=None, instances=None):
    """
    Deploy Cloud Hub(s) in AWS

    Endpoint: POST /cloudDeployment/aws/edgeconnects

    Parameters:
        accountId (string, required): ID of a registered AWS account on orchestrator which will be used to deploy appliances instances
        amiId (string, optional): Custom AMI id which will be used to deploy appliance
        awsTags (string, optional): AWS resource tags, must be a comma separated key-value pairs, e.g. tagName1=tagValue1,tagName2=tagValue2
        bandwidth (string, required): Expected bandwidth on appliance
        boost (boolean, required): Add capability to support Wan Optimization (i.e. boost) on appliance
        comment (string, optional): A short description of the deployment
        id (number, required): Orchestrator assigned deployment id
        instanceType (string, required): AWS instance type which will be used to deploy appliance
        instances (array, optional): Per appliance configurations
        name (string, required): Unique name of deployment, only alphanumerical letters and '-' are allowed in name, max length is 20
        numInstances (number, required): Number of appliances will be deployed
        provider (string, required): Cloud provider name
        region (string, required): AWS region in which appliance will be deployed
        sshKeyName (string, required): AWS ssh key name
        vpcCidr (string, required): AWS VPC CIDR in which appliance will be deployed

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS
    data = {}
    if accountId is not None:
        data["accountId"] = accountId
    if amiId is not None:
        data["amiId"] = amiId
    if awsTags is not None:
        data["awsTags"] = awsTags
    if bandwidth is not None:
        data["bandwidth"] = bandwidth
    if boost is not None:
        data["boost"] = boost
    if comment is not None:
        data["comment"] = comment
    if id is not None:
        data["id"] = id
    if instanceType is not None:
        data["instanceType"] = instanceType
    if instances is not None:
        data["instances"] = instances
    if name is not None:
        data["name"] = name
    if numInstances is not None:
        data["numInstances"] = numInstances
    if provider is not None:
        data["provider"] = provider
    if region is not None:
        data["region"] = region
    if sshKeyName is not None:
        data["sshKeyName"] = sshKeyName
    if vpcCidr is not None:
        data["vpcCidr"] = vpcCidr

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_destroy_deployed(id):
    """
    Destroy deployed appliances by deployment id

    Endpoint: DELETE /cloudDeployment/aws/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_aws_cloud(id):
    """
    Get AWS Cloud Hub deployment config by id

    Endpoint: GET /cloudDeployment/aws/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS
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

    Endpoint: PUT /cloudDeployment/aws/edgeconnects

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        comment (string, optional): deployment comment

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS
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
def add_instance_aws(id, availabilityZone=None, tag=None):
    """
    add instance in an existing aws cloud deployment

    Endpoint: POST /cloudDeployment/aws/edgeconnects/instance

    Parameters:
        id (number, required): Orchestrator assigned deployment id
        availabilityZone (string, optional): availabilityZone
        tag (string, optional): appliance tag

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS_INSTANCE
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
def get_aws_cloud(id):
    """
    Get AWS Cloud Hub deployment log

    Endpoint: GET /cloudDeployment/aws/edgeconnects/log

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS_LOG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_aws_cloud(id):
    """
    Get AWS Cloud Hub deployment cloud resources info

    Endpoint: GET /cloudDeployment/aws/edgeconnects/cloud-resources

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS_CLOUD_RESOURCES
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_aws_cloud_hub_deployment_status(id):
    """
    Get AWS Cloud Hub deployment status

    Endpoint: GET /cloudDeployment/aws/edgeconnects/deploy-status

    Parameters:
        id (number, required): Orchestrator assigned deployment id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDDEPLOYMENT_AWS_EDGECONNECTS_DEPLOY_STATUS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
