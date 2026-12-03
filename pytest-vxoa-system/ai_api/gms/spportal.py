"""
REST API functions for spportal

This module provides functions to interact with the Spportal REST API endpoints.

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


def get_number_times(secondaryAccountName=None):
    """
    Number of times account key has been changed

    Endpoint: GET /spPortal/account/key/changeCount

    Parameters:
        secondaryAccountName (string, optional): The secondary account name. Leave empty for the primary account.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_KEY_CHANGECOUNT
    query_params = []
    if secondaryAccountName is not None:
        query_params.append(f"secondaryAccountName={secondaryAccountName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_current_account_key_change_status(secondaryAccountName=None):
    """
    Current account key change status

    Endpoint: GET /spPortal/account/key/changeStatus

    Parameters:
        secondaryAccountName (string, optional): The secondary account name. Leave empty for the primary account.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_KEY_CHANGESTATUS
    query_params = []
    if secondaryAccountName is not None:
        query_params.append(f"secondaryAccountName={secondaryAccountName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_request_portal(secondaryAccountName=None):
    """
    Request Portal to generate a new account key

    Endpoint: PUT /spPortal/account/key/generate

    Parameters:
        secondaryAccountName (string, optional): The secondary account name. Leave empty for the primary account.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_KEY_GENERATE
    query_params = []
    if secondaryAccountName is not None:
        query_params.append(f"secondaryAccountName={secondaryAccountName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, {})
    
    # Validate response
    return response
def delete_old_account(secondaryAccountName=None):
    """
    Delete old account key from Portal

    Endpoint: DELETE /spPortal/account/oldKey

    Parameters:
        secondaryAccountName (string, optional): The secondary account name. Leave empty for the primary account.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_OLDKEY
    query_params = []
    if secondaryAccountName is not None:
        query_params.append(f"secondaryAccountName={secondaryAccountName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def add_assign_ec(licenses):
    """
    Assign EC-SP licenses on Portal

    Endpoint: POST /spPortal/account/license/appliance/ecsp/assign

    Parameters:
        licenses (array, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_ASSIGN
    data = {}
    if licenses is not None:
        data["licenses"] = licenses

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_ec_sp(cached=None):
    """
    Get EC-SP licenses from Portal

    Endpoint: GET /spPortal/account/license/appliance/ecsp/status

    Parameters:
        cached (boolean, optional): Determines whether or not to return cached data or fetch directly from Portal.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_STATUS
    query_params = []
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_unassign_ec(licenses):
    """
    Unassign EC-SP licenses on Portal

    Endpoint: POST /spPortal/account/license/appliance/ecsp/unassign

    Parameters:
        licenses (array, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_UNASSIGN
    data = {}
    if licenses is not None:
        data["licenses"] = licenses

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_account_license(cached=None):
    """
    Get account license feature from Portal

    Endpoint: GET /spPortal/account/license/type

    Parameters:
        cached (boolean, optional): Determines whether or not to return cached data or fetch directly from Portal.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_LICENSE_FEATURE
    query_params = []
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_account_license(cached=None):
    """
    Get account license type from Portal

    Endpoint: GET /spPortal/account/license/type

    Parameters:
        cached (boolean, optional): Determines whether or not to return cached data or fetch directly from Portal.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_LICENSE_TYPE
    query_params = []
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_test_appliance(nePk):
    """
    Test if appliance is reachable via WebSocket from orchestrator

    Endpoint: GET /spPortal/applianceWSStatus

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_APPLIANCEWSSTATUS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_application_groups():
    """
    Get application groups from portal

    Returns a collection of application groups

    Endpoint: GET /spPortal/applicationTags

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APP_GROUPS_TAGS_ALL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hpe_aruba():
    """
    Returns HPE Aruba Networking EdgeConnect Cloud Portal/default AppExpress application configurations

    Use this API to get all default/HPE Aruba Networking EdgeConnect Cloud Portal AppExpress application configurations

    Endpoint: GET /spPortal/appExpressAppConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_APPEXPRESSAPPCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for application groups data from portal

    Returns a hash code for application groups data. It is used as version number.

    Endpoint: GET /spPortal/applicationTags/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_APPLICATIONTAGS_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_broadcast_message():
    """
    Get Broadcast Message from Ecorg Portal

    This API returns broadcast message for from Ecorg portal.

    Endpoint: GET /spPortal/broadcastMessage

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_BROADCASTMESSAGE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_application_definition(start, limit):
    """
    Get application definition for Compound data from portal

    Endpoint: GET /spPortal/internetDb/ipIntelligence

    Parameters:
        start (integer, required): start id, start from 0
        limit (integer, required): limit number, maximum is 10000

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_COMPOUND_CLASSIFICATION
    query_params = []
    if start is not None:
        query_params.append(f"start={start}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_hash_code():
    """
    Get the hash code for application definition data for Compound data from portal

    Returns a hash code for application definition data. It is used as version number.

    Endpoint: GET /spPortal/compoundClassification/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_COMPOUND_CLASSIFICATION_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hpe_aruba():
    """
    Get HPE Aruba Networking EdgeConnect Cloud Portal registration information

    Endpoint: GET /spPortal/config

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_hpe_aruba(accountId=None, key=None, oldKey=None):
    """
    Post HPE Aruba Networking EdgeConnect Cloud Portal registration information

    Endpoint: POST /spPortal/account/secondary

    Parameters:
        accountId (string, optional)
        key (string, optional)
        oldKey (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CONFIG
    data = {}
    if accountId is not None:
        data["accountId"] = accountId
    if key is not None:
        data["key"] = key
    if oldKey is not None:
        data["oldKey"] = oldKey

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_hpe_aruba(account_configs=None):
    """
    Post HPE Aruba Networking EdgeConnect Cloud Portal registration information for secondary accounts. Note: This replaces the entire existing secondary accounts configuration with the configuration passed

    Endpoint: POST /spPortal/account/secondary

    Schema: SpPortalAccountSecondary - Map of account names to account configurations

    Parameters:
        account_configs (dict, optional): Dictionary mapping account names (strings) to account configuration objects.
                                          Each account config should have:
                                          - accountId (string): Account ID
                                          - key (string): Account key
                                          - oldKey (string, optional): Old account key
                                          Example: {\"account1\": {\"accountId\": \"id1\", \"key\": \"key1\", \"oldKey\": \"oldkey1\"}}

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ACCOUNT_SECONDARY
    data = account_configs if account_configs is not None else {}

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_to_silver_peak_portal_connectivity_status():
    """
    Get Orchestrator to Ecorg Portal connectivity status

    This API returns enums for portal connectivity status. 0: Unable to connect 1: Connected 2: Connecting

    Endpoint: GET /spPortal/connectivity

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CONNECTIVITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_to_portal_connectivity_status(portalUrl):
    """
    Get Orchestrator to Portal connectivity status

    Endpoint: GET /spPortal/connectivity/orchestrator

    Parameters:
        portalUrl (string, required): the Portal URL which Orchestrator will attempt to connect with

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CONNECTIVITY_ORCHESTRATOR
    query_params = []
    if portalUrl is not None:
        query_params.append(f"portalUrl={portalUrl}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_appliance_to_portal_connectivity_status(portalUrl):
    """
    Get Appliance to Portal connectivity status

    Endpoint: GET /spPortal/connectivity/appliance

    Parameters:
        portalUrl (string, required): the Portal URL which Appliances will attempt to connect with

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CONNECTIVITY_APPLIANCE
    query_params = []
    if portalUrl is not None:
        query_params.append(f"portalUrl={portalUrl}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_case(caseDesc, caseEmail, caseName, casePhone, casePrio, caseSubject, orchSerialNum):
    """
    Create a case

    Endpoint: POST /spPortal/createCaseWithPortal

    Parameters:
        caseDesc (string, required): Description
        caseEmail (string, required): Contact email address. If Orchestrator is not registered to Portal, a valid Ecorg support account email address is required in order to create a case.
        caseName (string, required): Contact name
        casePhone (string, required): Contact phone number
        casePrio (string, required): Priority. Accepted values: "P1 - Urgent", "P2 - High", "P3 - Normal", "P4 - Low"
        caseSubject (string, required): Subject
        orchSerialNum (string, required): Serial number for Orchestrator or appliance. NOTE: For Orchestrators, leave this field empty (""). For appliances, enter the nePk (E.g. "0.NE"). The corresponding serial number will then be retrieved based on these inputs

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_CREATECASEWITHPORTAL
    data = {}
    if caseDesc is not None:
        data["caseDesc"] = caseDesc
    if caseEmail is not None:
        data["caseEmail"] = caseEmail
    if caseName is not None:
        data["caseName"] = caseName
    if casePhone is not None:
        data["casePhone"] = casePhone
    if casePrio is not None:
        data["casePrio"] = casePrio
    if caseSubject is not None:
        data["caseSubject"] = caseSubject
    if orchSerialNum is not None:
        data["orchSerialNum"] = orchSerialNum

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_application_definition():
    """
    Get application definition for Domain Name from portal

    Returns an array of application definition

    Endpoint: GET /spPortal/dnsClassification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_DNSCLASSIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for application definition data for Domain Name from portal

    Returns a hash code for application definition data. It is used as version number.

    Endpoint: GET /spPortal/dnsClassification/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_DNSCLASSIFICATION_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_geolocation_information(ip):
    """
    Get geolocation information for a single ip from portal

    Endpoint: GET /spPortal/internetDb/geoLocateIp

    Parameters:
        ip (integer, required): IP Address to be geo located in 32-bit integer format

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_GEOLOCATEIP
    query_params = []
    if ip is not None:
        query_params.append(f"ip={ip}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_geolocation_information(ip_addresses):
    """
    Get geolocation information for multiple ip's from portal

    Returns a collection of GeoLocationObjects indexed by ip address value. IP addresses should be provided as array of 32-bit integers

    Endpoint: POST /spPortal/internetDb/geoLocateIp

    Parameters:
        ip_addresses (list): Array of IP addresses as 32-bit integers

    Request Body Schema:
        Array of integers (32-bit representation of IP addresses)
        Example: [167772161, 167772162] for <redacted-ip> and <redacted-ip>

    Note:
        To convert IP string to integer:
        import socket, struct
        ip_int = struct.unpack("!I", socket.inet_aton("<redacted-ip>"))[0]

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_GEOLOCATEIP
    response = postGmsRestSession(url, ip_addresses)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_application_definition(start, limit):
    """
    Get application definition data for Address Map from portal

    Returns an array of IP intelligence data which starts at start id with a total limit. Start id starts from 0. Maximum limit is 10000.

    Endpoint: GET /spPortal/internetDb/ipIntelligence

    Parameters:
        start (integer, required): start id, start from 0
        limit (integer, required): limit number, maximum is 10000

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_IPINTELLIGENCE
    query_params = []
    if start is not None:
        query_params.append(f"start={start}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_last_update():
    """
    Get the last update time for application definition data for Address Map from portal

    Returns a timestamp for application definition data. It is used as version number.

    Endpoint: GET /spPortal/internetDb/ipIntelligence/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_IPINTELLIGENCE_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_search_application(ip=None, filter=None):
    """
    Search application definition data for Address Map from portal

    Endpoint: GET /spPortal/internetDb/ipIntelligence/search

    Parameters:
        ip (integer, optional): IPv4 address in 32-bit integer format
        filter (string, optional): String filter

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_IPINTELLIGENCE_SEARCH
    query_params = []
    if ip is not None:
        query_params.append(f"ip={ip}")
    if filter is not None:
        query_params.append(f"filter={filter}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_count_application():
    """
    Get count for application definition data for Address Map from portal

    Endpoint: GET /spPortal/internetDb/ipIntelligence/total

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_IPINTELLIGENCE_TOTAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_service_id(matchAny=None, org=None, serviceIds=None, top=None):
    """
    Get service id to service details mapping

    Endpoint: GET /spPortal/internetDb/serviceIdToSaasId

    Parameters:
        matchAny (string, optional): Wildcard match on country, org, saasAppName
        org (string, optional): Wildcard match on org
        serviceIds (string, optional): Only return these serviceIds. Separate multiple serviceIds with a comma ',' 
        top (integer, optional): Return top x matches

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_SERVICEIDTOSAASID
    query_params = []
    if matchAny is not None:
        query_params.append(f"matchAny={matchAny}")
    if org is not None:
        query_params.append(f"org={org}")
    if serviceIds is not None:
        query_params.append(f"serviceIds={serviceIds}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_count_internet():
    """
    Get count of internet services on this appliance

    Endpoint: GET /spPortal/internetDb/serviceIdToSaasId/count

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_COUNT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_unique():
    """
    Get a list of unique countries in the internet services database

    This API returns collection of service id to country details [serviceId, saasId, country, countryCode, org, saasAppName, displayName, priority] mapping.

    Endpoint: GET /spPortal/internetDb/serviceIdToSaasId/countries

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_COUNTRIES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_unique():
    """
    Get a list of unique saas applications in the internet services database

    This API returns a list of saas applications

    Endpoint: GET /spPortal/internetDb/serviceIdToSaasId/saasApps

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_SAASAPPSS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_ip_protocol():
    """
    Get IP Protocol Numbers data

    This API returns list of IP Protocol Numbers

    Endpoint: GET /spPortal/ipProtocolNumbers

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_IPPROTOCOLNUMBERSP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_application_definition():
    """
    Get application definition for Meter Flow from portal

    Returns a collection of application definition

    Endpoint: GET /spPortal/meterFlowClassification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_METERFLOWCLASSIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for application definition data for Meter Flow from portal

    Returns a hash code for application definition data. It is used as version number.

    Endpoint: GET /spPortal/meterFlowClassification/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_METERFLOWCLASSIFICATION_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_application_definition():
    """
    Get application definition for IP Protocol, TCP Port, UDP Port from portal

    Returns a collection of application definition

    Endpoint: GET /spPortal/portProtocolClassification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_PORTPROTOCOL_CLASSIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for application definition data for IP Protocol, TCP Port, UDP Port from portal

    Returns a hash code for application definition data. It is used as version number.

    Endpoint: GET /spPortal/portProtocolClassification/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_PORTPROTOCOLCLASSIFICATION_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_current_gms_portal_registration_status():
    """
    Get current GMS-Portal registration status

    Endpoint: GET /spPortal/registration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_REGISTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_initiate_gms():
    """
    Initiate GMS-Portal Registration

    Use this API to reset the GMS-Portal registration state and initiate new Registration cycle. There is no post data required for this API, to edit portal credentials (Account Key, Account Name, Group, Site) use /gmsConfig/spPortal. Registration cycle may take up to two minutes to get an update from Portal, use GET /spPortal/registration to poll.

    Endpoint: POST /spPortal/registration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_REGISTRATION
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_current_gms_portal_registration_for_secondary_accounts_status():
    """
    Get current GMS-Portal registration status for secondary accounts

    Endpoint: GET /spPortal/registration/account

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_REGISTRATION_ACCOUNT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_initiate_gms():
    """
    Initiate GMS-Portal Registration for secondary accounts

    Use this API to reset the GMS-Portal registration state and initiate a new registration cycle with the secondary accounts. There is no post data required for this API, to edit portal credentials (Account Key, Account Name) use /spPortal/account/secondary. Registration cycle may take up to two minutes to get an update from Portal, use GET /spPortal/registration/account to poll.

    Endpoint: POST /spPortal/registration/account

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_REGISTRATION_ACCOUNT
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_application_definition():
    """
    Get application definition for SaaS data from portal

    Returns a collection of application definition

    Endpoint: GET /spPortal/saasClassification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_SAASCLASSIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for application definition data for SaaS data from portal

    Returns a hash code for application definition data. It is used as version number.

    Endpoint: GET /spPortal/saasClassification/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_SAASCLASSIFICATION_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_debug_api_to_view_current_all_portal_related_services_status():
    """
    Debug API to view current status of all Portal related services

    Endpoint: GET /spPortal/status

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_STATUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_tcp_udp():
    """
    Get TCP/UDP ports data

    This API returns list of TCP, UDP ports and their applications

    Endpoint: GET /spPortal/tcpUdpPorts

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_TCPUDPPORTS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_list_top():
    """
    Get list of top internet sites

    This API returns array of top internet sites fetched from HPE Aruba Networking EdgeConnect Cloud Portal

    Endpoint: GET /spPortal/topSites

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_TOPSITESP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_traffic_behavior():
    """
    Get traffic behavior categories from portal

    Returns a collection of traffic behavior configuration and names

    Endpoint: GET /spPortal/trafficBehavior

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_TRAFFICBEHAVIOR
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hash_code():
    """
    Get the hash code for traffic behavior categories data from portal

    Returns a hash code for traffic behavior data. It is used as version number.

    Endpoint: GET /spPortal/trafficBehavior/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_TRAFFICBEHAVIOR_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_zero_touch():
    """
    Get Zero Touch Provisioning information from Ecorg Portal

    This API returns ZTP info. 
    enableManualProvisioning: Require hardware appliances to be provisioned with the Account Name and Account Key in order to be discovered.

    Endpoint: GET /spPortal/ztp

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ZTP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_zero_touch(enableManualProvisioning=None):
    """
    Post Zero Touch Provisioning information to Ecorg Portal

    Endpoint: POST /spPortal/ztp

    Parameters:
        enableManualProvisioning (boolean, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SPPORTAL_ZTP
    data = {}
    if enableManualProvisioning is not None:
        data["enableManualProvisioning"] = enableManualProvisioning

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def create_hpe_aruba_simple(accountName, accountId=None, key=None, oldKey=None):
    """
    Convenience wrapper for add_hpe_aruba with individual parameters
    
    Constructs the proper accountName structure and calls add_hpe_aruba.
    Uses schema: SpPortalConfigSecondaryAccount
    
    Parameters:
        accountName (str, required): Key for the SpPortalConfigSecondaryAccount entry
        accountId (str, optional): 
        key (str, optional): 
        oldKey (str, optional): 
    
    Returns:
        Response data and status code
    
    Example:
        create_hpe_aruba_simple("accountName_value", "accountId_value", "key_value", "oldKey_value")
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if accountId is not None:
        entry_data["accountId"] = accountId
    if key is not None:
        entry_data["key"] = key
    if oldKey is not None:
        entry_data["oldKey"] = oldKey

    # Construct the map with the key
    data_map = {accountName: entry_data}

    return add_hpe_aruba(data_map)
