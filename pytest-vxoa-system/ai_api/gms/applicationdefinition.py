"""
REST API functions for applicationdefinition

This module provides functions to interact with the Applicationdefinition REST API endpoints.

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


def get_user_appexpress(resourceKey):
    """
    Returns user defined AppExpress application configurations

    Endpoint: GET /applicationDefinition/appExpressAppConfig

    Parameters:
        resourceKey (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_APPEXPRESSAPPCONFIG
    query_params = []
    if resourceKey is not None:
        query_params.append(f"resourceKey={resourceKey}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_user_application(domain):
    """
    Create user defined application AppExpress application config

    Endpoint: POST /applicationDefinition/dnsClassification2/deleteDomain

    Parameters:
        domain (string, required): Domain name, no slash

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_APPEXPRESSAPPCONFIG
    data = {}
    if domain is not None:
        data["domain"] = domain

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_appexpress_group(groupName=None):
    """
    Returns AppExpress group configurations

    Endpoint: GET /applicationDefinition/appExpressGroup/association

    Parameters:
        groupName (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_EXPRESS_GROUP_CONFIG
    query_params = []
    if groupName is not None:
        query_params.append(f"groupName={groupName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_create_modify(id, addresses=None, application=None, domains=None, enabled=None, ports=None, processedAt=None, saasId=None, threshold=None):
    """
    Create/Modify AppExpress group config

    Endpoint: POST /applicationDefinition/saasClassification

    Parameters:
        id (integer, required): id
        addresses (array, optional): Array of subnets associated with this cloud application.
        application (string, optional): Name of cloud application
        domains (array, optional): Array of domain names associated with this cloud application.
        enabled (boolean, optional): For internal use
        ports (array, optional): Array of ports associated with this cloud application
        processedAt (string, optional): For internal use
        saasId (number, optional): Unique identifier for cloud application
        threshold (number, optional): Default RTT threshold value from portal

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_EXPRESS_GROUP_CONFIG
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if addresses is not None:
        data["addresses"] = addresses
    if application is not None:
        data["application"] = application
    if domains is not None:
        data["domains"] = domains
    if enabled is not None:
        data["enabled"] = enabled
    if ports is not None:
        data["ports"] = ports
    if processedAt is not None:
        data["processedAt"] = processedAt
    if saasId is not None:
        data["saasId"] = saasId
    if threshold is not None:
        data["threshold"] = threshold

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def deletes_appexpress(groupName):
    """
    Deletes AppExpress group

    Use this API to remove AppExpress group.

    Endpoint: DELETE /applicationDefinition/appExpressGroup/config

    Parameters:
        groupName (string, required): AppExpress group name to remove

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_EXPRESS_GROUP_CONFIG
    query_params = []
    if groupName is not None:
        query_params.append(f"groupName={groupName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appexpress_group(groupName=None):
    """
    Returns AppExpress group associations

    Use this API to get association for single or all AppExpress groups

    Endpoint: GET /applicationDefinition/appExpressGroup/association

    Parameters:
        groupName (string, optional): 

    Expected Response Codes:
        200: All existing AppExpress group associations information

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_EXPRESS_GROUP_ASSOCIATION
    query_params = []
    if groupName is not None:
        query_params.append(f"groupName={groupName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(associations):
    """
    Create/Modify AppExpress group config

    Warning: This API is not used for editing a single AppExpress group association. Please use the same GET API to find all existing AppExpress group associations information first and use this API to associate AppExpress group config.

    Endpoint: POST /applicationDefinition/appExpressGroup/association

    Parameters:
        associations (list, required): Array of AppExpressGroupAssociations objects
            Each object contains:
            - nePk (string, required): NePk Id
            - appExpressGroupName (string, required): AppExpress group name

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> associations = [
        ...     {"nePk": "1.NE", "appExpressGroupName": "AppGroup1"},
        ...     {"nePk": "2.NE", "appExpressGroupName": "AppGroup2"}
        ... ]
        >>> add_create_modify(associations)
    """
    url = GmsRestURL.APP_EXPRESS_GROUP_ASSOCIATION
    response = postGmsRestSession(url, associations)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_user_application(resourceKey):
    """
    return user defined application groups

    Endpoint: GET /applicationDefinition/applicationTags

    Parameters:
        resourceKey (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST
    query_params = []
    if resourceKey is not None:
        query_params.append(f"resourceKey={resourceKey}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_1_create(mode=None, apps=None, parentGroup=None):
    """
    (1) Create user defined application groups (2) Change mode to application groups and user defined applications

    Endpoint: POST /applicationDefinition/applicationTags

    Parameters:
        mode (string, optional): either 'old' or 'new'
        apps (array, optional)
        parentGroup (array, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST
    query_params = []
    if mode is not None:
        query_params.append(f"mode={mode}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if apps is not None:
        data["apps"] = apps
    if parentGroup is not None:
        data["parentGroup"] = parentGroup

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_search_application(pattern, limit=None):
    """
    Search application groups based on wildcard and limit

    Use this api to search application groups

    Endpoint: POST /applicationDefinition/applicationTags/wildcard

    Parameters:
        pattern (string, required): Search pattern/wildcard
        limit (number, optional): Maximum number of results (default is 30)

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_search_application(pattern="web*", limit=50)
    """
    url = GmsRestURL.APPLICATIONDEFINITION_APPLICATIONTAGS_WILDCARD
    
    data = {
        "pattern": pattern
    }
    
    if limit is not None:
        data["limit"] = limit
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_search_applications(pattern, limit=None):
    """
    Search applications based on wildcard and limit

    Use this api to search application

    Endpoint: POST /applicationDefinition/applications/wildcard

    Parameters:
        pattern (string, required): Search pattern/wildcard
        limit (number, optional): Maximum number of results (default is 30)

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_search_applications(pattern="zoom*", limit=100)
    """
    url = GmsRestURL.APP_DEFINITION_COMPOUND_WILDCARD_POST
    
    data = {
        "pattern": pattern
    }
    
    if limit is not None:
        data["limit"] = limit
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_user_data(base, resourceKey):
    """
    return user defined data for Compound classification

    Endpoint: GET /applicationDefinition

    Parameters:
        base (string, required)
        resourceKey (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_COMPOUND_GET
    query_params = []
    if base is not None:
        query_params.append(f"base={base}")
    if resourceKey is not None:
        query_params.append(f"resourceKey={resourceKey}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_auto_update(base, portProtocolClassification, dnsClassification, ipIntelligenceClassification, meterFlowClassification, compoundClassification, saasClassification):
    """
    Set Auto Update value in the application definition

    Endpoint: POST /applicationDefinition/autoUpdates

    Parameters:
        base (string, required)
        portProtocolClassification (string, required)
        dnsClassification (string, required)
        ipIntelligenceClassification (string, required)
        meterFlowClassification (string, required)
        compoundClassification (string, required)
        saasClassification (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_AUTOUPDATES
    query_params = []
    if base is not None:
        query_params.append(f"base={base}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if portProtocolClassification is not None:
        data["portProtocolClassification"] = portProtocolClassification
    if dnsClassification is not None:
        data["dnsClassification"] = dnsClassification
    if ipIntelligenceClassification is not None:
        data["ipIntelligenceClassification"] = ipIntelligenceClassification
    if meterFlowClassification is not None:
        data["meterFlowClassification"] = meterFlowClassification
    if compoundClassification is not None:
        data["compoundClassification"] = compoundClassification
    if saasClassification is not None:
        data["saasClassification"] = saasClassification

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_order_user(rule_ids):
    """
    Change the order of user defined application related to Compound data

    Use this api to change the order for all user defined application for Compound data. Please use the GET api to find all the ids. You need to include all the ids which are less or equal to 50000. You are not allowed to change the order for rules from portal.

    Endpoint: POST /applicationDefinition/compoundClassification/reorder

    Parameters:
        rule_ids (list, required): Array of numbers representing compound classification rule IDs
                                   Must include all IDs <= 50000

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> rule_ids = [100, 200, 300, 150, 250]
        >>> add_order_user(rule_ids)
    """
    url = GmsRestURL.APP_DEFINITION_COMPOUND_REORDER_POST
    response = postGmsRestSession(url, rule_ids)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_application(id):
    """
    Delete user defined application related to Compound data

    Endpoint: DELETE /applicationDefinition/saasClassification

    Parameters:
        id (integer, required): id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_COMPOUND_POST
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_create_modify(queryId, confidence, description, disabled, dscp, dst_dns, dst_geo, dst_ip, dst_port, dst_service, either_dns, either_geo, either_ip, either_port, either_service, recordId, name, protocol, src_dns, src_geo, src_ip, src_port, src_service, vlan):
    """
    Create/modify user defined application related to Compound data

    Use this api to create or modify a user defined application for Compound data

    Endpoint: POST /applicationDefinition/compoundClassification

    Parameters:
        queryId (integer, required): Query parameter id
        confidence (number, required): minimum 0, maximum 100
        description (string, required): 
        disabled (boolean, required): 
        dscp (string, required): DSCP. Leave this empty if you don't want to config this field
        dst_dns (string, required): destination dns. Leave this empty if you don't want to config this field
        dst_geo (string, required): destination geo location. Leave this empty if you don't want to config this field
        dst_ip (string, required): destination ip(IPv4) with subnet or range, e.g '<redacted-ip>/32' or '<redacted-ip>-222' or '<redacted-ip>/32, <redacted-ip>-222'. Leave this empty if you don't want to config this field
        dst_port (string, required): destination port number or range, e.g '12345' or '123-456' or '33,44,55-66'. Leave this empty if you don't want to config this field
        dst_service (string, required): destination service (saas app name or organization). Leave this empty if you don't want to config this field
        either_dns (string, required): either dns. If you specified the 'src_dns' or 'dst_dns', please leave this empty. Leave this empty if you don't want to config this field
        either_geo (string, required): either geo location. If you specified the 'src_geo' or 'dst_geo', please leave this empty. Leave this empty if you don't want to config this field
        either_ip (string, required): either ip(IPv4) with subnet or range, e.g '<redacted-ip>/32' or '<redacted-ip>-222' or '<redacted-ip>/32, <redacted-ip>-222'. If you specified the 'src_ip' or 'dst_ip', please leave this empty. Leave this empty if you don't want to config this field
        either_port (string, required): either src or destination port number or range, e.g '12345' or '123-456' or '33,44,55-66'. If you specified the 'src_port' or 'dst_port', please leave this empty. Leave this empty if you don't want to config this field
        either_service (string, required): either service (saas app name or organization). If you specified the 'src_service' or 'dst_service', please leave this empty. Leave this empty if you don't want to config this field
        recordId (number, required): Record id. id > 50000 is the record from portal modified by user. Please use the get api to find id
        name (string, required): application name
        protocol (string, required): protocol, e.g 'tcp'. Leave this empty if you don't want to config this field
        src_dns (string, required): src dns. Leave this empty if you don't want to config this field
        src_geo (string, required): src geo location. Leave this empty if you don't want to config this field
        src_ip (string, required): src ip(IPv4) with subnet or range, e.g '<redacted-ip>/32' or '<redacted-ip>-222' or '<redacted-ip>/32, <redacted-ip>-222'. Leave this empty if you don't want to config this field
        src_port (string, required): src port number or range, e.g '12345' or '123-456' or '33,44,55-66'. Leave this empty if you don't want to config this field
        src_service (string, required): src service (saas app name or organization). Leave this empty if you don't want to config this field
        vlan (string, required): interface. Leave this empty if you don't want to config this field

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_COMPOUND_POST
    query_params = []
    if queryId is not None:
        query_params.append(f"id={queryId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if confidence is not None:
        data["confidence"] = confidence
    if description is not None:
        data["description"] = description
    if disabled is not None:
        data["disabled"] = disabled
    if dscp is not None:
        data["dscp"] = dscp
    if dst_dns is not None:
        data["dst_dns"] = dst_dns
    if dst_geo is not None:
        data["dst_geo"] = dst_geo
    if dst_ip is not None:
        data["dst_ip"] = dst_ip
    if dst_port is not None:
        data["dst_port"] = dst_port
    if dst_service is not None:
        data["dst_service"] = dst_service
    if either_dns is not None:
        data["either_dns"] = either_dns
    if either_geo is not None:
        data["either_geo"] = either_geo
    if either_ip is not None:
        data["either_ip"] = either_ip
    if either_port is not None:
        data["either_port"] = either_port
    if either_service is not None:
        data["either_service"] = either_service
    if recordId is not None:
        data["id"] = recordId
    if name is not None:
        data["name"] = name
    if protocol is not None:
        data["protocol"] = protocol
    if src_dns is not None:
        data["src_dns"] = src_dns
    if src_geo is not None:
        data["src_geo"] = src_geo
    if src_ip is not None:
        data["src_ip"] = src_ip
    if src_port is not None:
        data["src_port"] = src_port
    if src_service is not None:
        data["src_service"] = src_service
    if vlan is not None:
        data["vlan"] = vlan

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_application(domain):
    """
    Delete user defined application related to Domain Name

    Use this api to delete a user defined application for Domain Name

    Endpoint: DELETE /applicationDefinition/dnsClassification

    Parameters:
        domain (string, required): domain

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST
    query_params = []
    if domain is not None:
        query_params.append(f"domain={domain}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(domainQuery, description, disabled, domain, name, priority):
    """
    Create/modify user defined application related to Domain Name

    Use this api to create or modify a user defined application for domain name

    Endpoint: POST /applicationDefinition/dnsClassification

    Parameters:
        domainQuery (string, required): Domain identifier for query parameter
        description (string, required): 
        disabled (boolean, required): 
        domain (string, required): Domain name, no slash for request body
        name (string, required): application name
        priority (number, required): minimum 0, maximum 100

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST
    query_params = []
    if domainQuery is not None:
        query_params.append(f"domain={domainQuery}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if description is not None:
        data["description"] = description
    if disabled is not None:
        data["disabled"] = disabled
    if domain is not None:
        data["domain"] = domain
    if name is not None:
        data["name"] = name
    if priority is not None:
        data["priority"] = priority

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_user_application(domain):
    """
    Delete user defined application related to Domain Name

    Use this api to delete a user defined application for Domain Name

    Endpoint: POST /applicationDefinition/dnsClassification2/deleteDomain

    Parameters:
        domain (string, required): Domain name, no slash

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_DOMAIN_NAME_DELETE2
    data = {}
    if domain is not None:
        data["domain"] = domain

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(name, description, domain, disabled, priority):
    """
    Create/modify user defined application related to Domain Name

    Use this api to create or modify a user defined application for domain name

    Endpoint: POST /applicationDefinition/dnsClassification2/domain

    Parameters:
        name (string, required): Application name
        description (string, required): Application description
        domain (string, required): Domain name (no slash)
        disabled (boolean, required): Whether the application is disabled
        priority (number, required): Priority (min 0, max 100)

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_create_modify(
        ...     name="CustomApp",
        ...     description="Custom domain application",
        ...     domain="example.com",
        ...     disabled=False,
        ...     priority=50
        ... )
    """
    url = GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST2
    
    data = {
        "name": name,
        "description": description,
        "domain": domain,
        "disabled": disabled,
        "priority": priority
    }
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_application(ipStart, ipEnd):
    """
    Delete user defined application related to Address Map

    Use this api to delete a user defined application for Address Map

    Endpoint: DELETE /applicationDefinition/ipIntelligenceClassification

    Parameters:
        ipStart (integer, required): starting ip, IPv4 address in 32-bit integer format
        ipEnd (integer, required): ending ip, IPv4 address in 32-bit integer format

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_ADDRESS_MAP_GET
    query_params = []
    if ipStart is not None:
        query_params.append(f"ipStart={ipStart}")
    if ipEnd is not None:
        query_params.append(f"ipEnd={ipEnd}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(ipStart, ipEnd, country, country_code, description, name, org, priority, subattributes, ip_end=None, ip_start=None):
    """
    Create/modify user defined application related to Address Map

    Use this api to create or modify a user defined application for Address Map

    Endpoint: POST /applicationDefinition/ipIntelligenceClassification

    Parameters:
        ipStart (integer, required): starting ip, IPv4 address in 32-bit integer format
        ipEnd (integer, required): ending ip, IPv4 address in 32-bit integer format
        country (string, required): 
        country_code (string, required): 
        description (string, required): 
        ip_end (integer, optional): Ending IPv4 address in 32-bit integer format
        ip_start (integer, optional): Starting IPv4 address in 32-bit integer format
        name (string, required): application name
        org (string, required): 
        priority (number, required): minimum 0, maximum 100
        subattributes (string, required): subattributes in json format in string. default value must be '{\\"msinstance\\":\\"\\",\\"mscategory\\":\\"\\",\\"proxy\\":\\"0\\"}'

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_ADDRESS_MAP_GET
    query_params = []
    if ipStart is not None:
        query_params.append(f"ipStart={ipStart}")
    if ipEnd is not None:
        query_params.append(f"ipEnd={ipEnd}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if country is not None:
        data["country"] = country
    if country_code is not None:
        data["country_code"] = country_code
    if description is not None:
        data["description"] = description
    if ip_end is not None:
        data["ip_end"] = ip_end
    if ip_start is not None:
        data["ip_start"] = ip_start
    if name is not None:
        data["name"] = name
    if org is not None:
        data["org"] = org
    if priority is not None:
        data["priority"] = priority
    if subattributes is not None:
        data["subattributes"] = subattributes

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(name, priority):
    """
    Create/modify user defined application confidence to override portal provided Address Map for named apps

    Use this api to create or modify a confidence value to override portal provided Address Map for named apps

    Endpoint: POST /applicationDefinition/ipIntelligenceConfidence

    Parameters:
        name (string, required): application name
        priority (number, required): minimum 0, maximum 100

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_IPINTELLIGENCECONFIDENCE
    data = {}
    if name is not None:
        data["name"] = name
    if priority is not None:
        data["priority"] = priority

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_confidence(name):
    """
    Delete user defined confidence value for the named application

    Endpoint: DELETE /applicationDefinition/ipIntelligenceConfidence

    Parameters:
        name (string, required): name of the application to be cleared of the user defined confidence override

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_IPINTELLIGENCECONFIDENCE
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_user_confidence(name):
    """
    Retrieve user defined confidence value for the named application

    Endpoint: GET /applicationDefinition/ipIntelligenceConfidence

    Parameters:
        name (string, required): name of the application to for which user defined confidence may have been defined

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_IPINTELLIGENCECONFIDENCE
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def delete_user_application(flowType, mid):
    """
    Delete user defined application related to Meter Flow

    Use this api to delete a user defined application for Meter Flow

    Endpoint: DELETE /applicationDefinition/meterFlowClassification

    Parameters:
        flowType (string, required): flow type, e.g. MF
        mid (integer, required): id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_METER_FLOW_GET
    query_params = []
    if flowType is not None:
        query_params.append(f"flowType={flowType}")
    if mid is not None:
        query_params.append(f"mid={mid}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(flowTypeQuery, midQuery, description, disabled, flowType, mid, name, priority):
    """
    Create/modify user defined application related to Meter Flow

    Use this api to create or modify a user defined application for Meter Flow

    Endpoint: POST /applicationDefinition/meterFlowClassification

    Parameters:
        flowTypeQuery (string, required): flow type for query parameter, e.g. MF
        midQuery (integer, required): id for query parameter
        description (string, required): 
        disabled (boolean, required): 
        flowType (string, required): flow type for request body, e.g. MF
        mid (number, required): id for request body, starting from 1
        name (string, required): application name
        priority (number, required): minimum 0, maximum 100

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_METER_FLOW_GET
    query_params = []
    if flowTypeQuery is not None:
        query_params.append(f"flowType={flowTypeQuery}")
    if midQuery is not None:
        query_params.append(f"mid={midQuery}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if description is not None:
        data["description"] = description
    if disabled is not None:
        data["disabled"] = disabled
    if flowType is not None:
        data["flowType"] = flowType
    if mid is not None:
        data["mid"] = mid
    if name is not None:
        data["name"] = name
    if priority is not None:
        data["priority"] = priority

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_application(port, protocol):
    """
    Delete user defined application related to IP Protocol, TCP Port, UDP Port

    Use this api to delete a user defined application for IP Protocol(port=0), TCP Protocol(protocol=6), UDP Protocol(protocol=17)

    Endpoint: DELETE /applicationDefinition/portProtocolClassification

    Parameters:
        port (integer, required): port number
        protocol (integer, required): protocol number

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG
    query_params = []
    if port is not None:
        query_params.append(f"port={port}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(portQuery, protocolQuery, description, disabled, name, port, priority, protocol):
    """
    Create/modify user defined application related to IP Protocol, TCP Port, UDP Port

    Use this api to create or modify a user defined application for IP Protocol(port=0), TCP Protocol(protocol=6), UDP Protocol(protocol=17)

    Endpoint: POST /applicationDefinition/portProtocolClassification

    Parameters:
        portQuery (integer, required): port number for query parameter
        protocolQuery (integer, required): protocol number for query parameter
        description (string, required): 
        disabled (boolean, required): 
        name (string, required): application name
        port (number, required): Port number for request body, user 0 for IP Protocol application
        priority (number, required): minimum 0, maximum 100
        protocol (number, required): Protocol number for request body, user 6 for TCP Port application , 17 for UDP Port application

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG
    query_params = []
    if portQuery is not None:
        query_params.append(f"port={portQuery}")
    if protocolQuery is not None:
        query_params.append(f"protocol={protocolQuery}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if description is not None:
        data["description"] = description
    if disabled is not None:
        data["disabled"] = disabled
    if name is not None:
        data["name"] = name
    if port is not None:
        data["port"] = port
    if priority is not None:
        data["priority"] = priority
    if protocol is not None:
        data["protocol"] = protocol

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_user_application(id):
    """
    Delete user defined application related to SaaS data

    Use this api to delete a user defined application for SaaS data

    Endpoint: DELETE /applicationDefinition/saasClassification

    Parameters:
        id (integer, required): id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION_DEFINATION
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_create_modify(id, addresses=None, application=None, domains=None, enabled=None, ports=None, processedAt=None, saasId=None, threshold=None):
    """
    Create/modify user defined application related to SaaS data

    Use this api to create or modify a user defined application for SaaS data. Set the saasId to -1 if you need to create a new SaaS application.

    Endpoint: POST /applicationDefinition/saasClassification

    Parameters:
        id (integer, required): id
        addresses (array, optional): Array of subnets associated with this cloud application.
        application (string, optional): Name of cloud application
        domains (array, optional): Array of domain names associated with this cloud application.
        enabled (boolean, optional): For internal use
        ports (array, optional): Array of ports associated with this cloud application
        processedAt (string, optional): For internal use
        saasId (number, optional): Unique identifier for cloud application
        threshold (number, optional): Default RTT threshold value from portal

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION_DEFINATION
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if addresses is not None:
        data["addresses"] = addresses
    if application is not None:
        data["application"] = application
    if domains is not None:
        data["domains"] = domains
    if enabled is not None:
        data["enabled"] = enabled
    if ports is not None:
        data["ports"] = ports
    if processedAt is not None:
        data["processedAt"] = processedAt
    if saasId is not None:
        data["saasId"] = saasId
    if threshold is not None:
        data["threshold"] = threshold

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_modification_times():
    """
    Retrieve the modification times, and hash codes of application and group definitions

    Use this API to retrieve the modification time, and hash codes of application and group definitions.

    Endpoint: GET /applicationDefinition/updatedTime

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONDEFINITION_UPDATEDTIME
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response



# Convenience wrapper functions


def create_user_application_simple(appNameInLowerCase, id=None, appIndex=None, name=None, type=None, monitor=None, appExpressEnabled=None, useCloudPortalConfig=None, cloudPortalDataAvailable=None, probes=None, satisfiedQoEThreshold=None, tolerableQoEThreshold=None):
    """
    Convenience wrapper for add_user_application with individual parameters
    
    Constructs the proper appNameInLowerCase structure and calls add_user_application.
    Uses schema: AppExpressAppConfig
    
    Parameters:
        appNameInLowerCase (str, required): Key for the AppExpressAppConfig entry
        id (int, optional): 
        appIndex (int, optional): 
        name (str, optional): 
        type (str, optional): Currently only app is allowed.
        monitor (bool, optional): 
        appExpressEnabled (bool, optional): 
        useCloudPortalConfig (bool, optional): 
        cloudPortalDataAvailable (bool, optional): 
        probes (list, optional): List of probes.
        satisfiedQoEThreshold (float, optional): 
        tolerableQoEThreshold (float, optional): 
    
    Returns:
        Response data and status code
    
    Example:
        create_user_application_simple("appNameInLowerCase_value", 123, 123, "name_value")
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if id is not None:
        entry_data["id"] = id
    if appIndex is not None:
        entry_data["appIndex"] = appIndex
    if name is not None:
        entry_data["name"] = name
    if type is not None:
        entry_data["type"] = type
    if monitor is not None:
        entry_data["monitor"] = monitor
    if appExpressEnabled is not None:
        entry_data["appExpressEnabled"] = appExpressEnabled
    if useCloudPortalConfig is not None:
        entry_data["useCloudPortalConfig"] = useCloudPortalConfig
    if cloudPortalDataAvailable is not None:
        entry_data["cloudPortalDataAvailable"] = cloudPortalDataAvailable
    if probes is not None:
        entry_data["probes"] = probes
    if satisfiedQoEThreshold is not None:
        entry_data["satisfiedQoEThreshold"] = satisfiedQoEThreshold
    if tolerableQoEThreshold is not None:
        entry_data["tolerableQoEThreshold"] = tolerableQoEThreshold

    # Construct the map with the key
    data_map = {appNameInLowerCase: entry_data}

    return add_user_application(data_map)


def create_1_create_simple(userDefinedGroupName, apps=None, parentGroup=None):
    """
    Convenience wrapper for add_1_create with individual parameters
    
    Constructs the proper userDefinedGroupName structure and calls add_1_create.
    Uses schema: appObj
    
    Parameters:
        userDefinedGroupName (str, required): Key for the appObj entry
        apps (list, optional): 
        parentGroup (list, optional): 
    
    Returns:
        Response data and status code
    
    Example:
        create_1_create_simple("userDefinedGroupName_value", [], [])
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if apps is not None:
        entry_data["apps"] = apps
    if parentGroup is not None:
        entry_data["parentGroup"] = parentGroup

    # Construct the map with the key
    data_map = {userDefinedGroupName: entry_data}

    return add_1_create(data_map)
