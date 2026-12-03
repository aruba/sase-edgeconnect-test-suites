"""
REST API functions for gmsremoteauth

This module provides functions to interact with the Gmsremoteauth REST API endpoints.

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


def get_radius_tacacs():
    """
    Get current configured RADIUS, TACACS+ or OAuth servers configuration

    Endpoint: GET /gmsRemoteAuth

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_REMOTE_AUTH
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_jwt_configurations(id=None):
    """
    Get all current configured JWT configurations

    Endpoint: GET /gmsRemoteAuth/JWT

    Parameters:
        id (string, optional): ID for the JWT config in gmsConfig table

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_JWT
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_new_jwt(jwt_config):
    """
    Create a new JWT config. Returns the ID of the new config

    Endpoint: POST /gmsRemoteAuth/JWT

    Parameters:
        jwt_config (dict, required): jwtConfig object with:
            Required:
                "auditor": string - value of aud field in JWT,
                "cert": string - Signing Key or Certificate used to verify JWT token,
                "issuer": string - value of iss field in JWT,
                "name": string - name for this JWT config,
                "userNameKey": string - key match for user name in ID Token
            Optional:
                "applianceAccessGroupKey": string - key match for RBAC appliance access group in ID Token,
                "clientSecret": string - the client secret required for OIDC 3 Step Authorization,
                "defaultRole": string - the default RBAC role assigned to user if role is not specified in id_token,
                "jwkUrl": string - URL of JWK json,
                "oidcUrl": string - the URL Orchestrator retrieves the id_token from for OIDC 3 Step Authorization,
                "roleKey": string - key match for RBAC roles in ID Token,
                "validationWindow": integer - maximum amount of time expiration can be ahead of current time in seconds

    Expected Response Codes:
        200: No response was specified

    Example:
        config = {
            "name": "MyJWT",
            "issuer": "https://auth.example.com",
            "auditor": "my-app",
            "cert": "-----BEGIN CERTIFICATE-----...",
            "userNameKey": "email",
            "defaultRole": "read-only"
        }
        add_new_jwt(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_JWT
    response = postGmsRestSession(url, jwt_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_jwt_configuration(id):
    """
    Delete JWT configuration matched to the JWT name

    Endpoint: DELETE /gmsRemoteAuth/JWT

    Parameters:
        id (string, required): ID for the JWT config in gmsConfig table

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_JWT
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def update_jwt_configuration(id, auditor, cert, issuer, name, userNameKey, applianceAccessGroupKey=None, clientSecret=None, defaultRole=None, jwkUrl=None, oidcUrl=None, roleKey=None, validationWindow=None):
    """
    Update JWT configuration matched to the JWT name

    Endpoint: PUT /gmsRemoteAuth/JWT

    Parameters:
        id (string, required): ID for the JWT config in gmsConfig table
        applianceAccessGroupKey (string, optional): key match for RBAC appliance access group in ID Token
        auditor (string, required): value of aud field in JWT
        cert (string, required): Signing Key or Certificate used to verify JWT token
        clientSecret (string, optional): the client secret required for OIDC 3 Step Authorization
        defaultRole (string, optional): the default RBAC role assigned to user if role is not specified in id_token
        issuer (string, required): value of iss field in JWT
        jwkUrl (string, optional): URL of JWK json
        name (string, required): name for this JWT config
        oidcUrl (string, optional): the URL Orchestrator retrieves the id_token from for OIDC 3 Step Authorization
        roleKey (string, optional): key match for RBAC roles in ID Token
        userNameKey (string, required): key match for user name in ID Token
        validationWindow (integer, optional): maximum amount of time expiration can be ahead of current time in seconds. 0 means that expiration can be indefinitely ahead of current time

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_JWT
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if applianceAccessGroupKey is not None:
        data["applianceAccessGroupKey"] = applianceAccessGroupKey
    if auditor is not None:
        data["auditor"] = auditor
    if cert is not None:
        data["cert"] = cert
    if clientSecret is not None:
        data["clientSecret"] = clientSecret
    if defaultRole is not None:
        data["defaultRole"] = defaultRole
    if issuer is not None:
        data["issuer"] = issuer
    if jwkUrl is not None:
        data["jwkUrl"] = jwkUrl
    if name is not None:
        data["name"] = name
    if oidcUrl is not None:
        data["oidcUrl"] = oidcUrl
    if roleKey is not None:
        data["roleKey"] = roleKey
    if userNameKey is not None:
        data["userNameKey"] = userNameKey
    if validationWindow is not None:
        data["validationWindow"] = validationWindow

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_oauth_servers(id=None):
    """
    Get all current configured OAuth servers configuration

    Endpoint: GET /gmsRemoteAuth/OAuth

    Parameters:
        id (integer, optional): OAuth server id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_OAUTH
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_new_oauth(oauth_config):
    """
    Create a new OAuth server config

    Endpoint: POST /gmsRemoteAuth/OAuth

    Parameters:
        oauth_config (dict, required): oauthServer object with:
            Required:
                "authenticationUrl": string - URL for Authentication,
                "authorizationScopes": string - Comma separated scopes, openid is required scope,
                "clientID": string - Client ID,
                "clientSecret": number - Client Secret,
                "name": string - OAuth server name,
                "tokenUrl": string - URL for get token,
                "usernameKey": string - key match for user name in ID Token
            Optional:
                "applianceAccessGroupKey": string - key match for RBAC appliance access group in ID Token,
                "defaultRole": string - Default role for all OAuth users,
                "rolesKey": string - key match for RBAC roles in ID Token

    Expected Response Codes:
        200: No response was specified

    Example:
        config = {
            "name": "MyOAuth",
            "authenticationUrl": "https://oauth.example.com/auth",
            "tokenUrl": "https://oauth.example.com/token",
            "clientID": "my-client-id",
            "clientSecret": 12345,
            "authorizationScopes": "openid,profile,email",
            "usernameKey": "email",
            "defaultRole": "read-only"
        }
        add_new_oauth(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_OAUTH
    response = postGmsRestSession(url, oauth_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_oauth_servers(id):
    """
    Delete OAuth servers configuration matched to the id

    Endpoint: DELETE /gmsRemoteAuth/OAuth

    Parameters:
        id (integer, required): OAuth server id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_OAUTH
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def update_oauth_servers(id, authenticationUrl, authorizationScopes, clientID, clientSecret, name, tokenUrl, usernameKey, applianceAccessGroupKey=None, defaultRole=None, rolesKey=None):
    """
    Update OAuth servers configuration matched to the id

    Endpoint: PUT /gmsRemoteAuth/OAuth

    Parameters:
        id (integer, required): OAuth server id
        applianceAccessGroupKey (string, optional): key match for RBAC appliance access group in ID Token
        authenticationUrl (string, required): URL for Authentication
        authorizationScopes (string, required): Comma separated scopes,  openid is required scope
        clientID (string, required): Client ID
        clientSecret (number, required): Client Secret
        defaultRole (string, optional): Default role for all OAuth users (Specific role assignment for the user in Orchestrator/OAuth Server overrides the default role).
        name (string, required): OAuth server name
        rolesKey (string, optional): key match for RBAC roles in ID Token
        tokenUrl (string, required): URL for get token
        usernameKey (string, required): key match for user name in ID Token

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_OAUTH
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if applianceAccessGroupKey is not None:
        data["applianceAccessGroupKey"] = applianceAccessGroupKey
    if authenticationUrl is not None:
        data["authenticationUrl"] = authenticationUrl
    if authorizationScopes is not None:
        data["authorizationScopes"] = authorizationScopes
    if clientID is not None:
        data["clientID"] = clientID
    if clientSecret is not None:
        data["clientSecret"] = clientSecret
    if defaultRole is not None:
        data["defaultRole"] = defaultRole
    if name is not None:
        data["name"] = name
    if rolesKey is not None:
        data["rolesKey"] = rolesKey
    if tokenUrl is not None:
        data["tokenUrl"] = tokenUrl
    if usernameKey is not None:
        data["usernameKey"] = usernameKey

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_radius_server():
    """
    Delete RADIUS server config

    Endpoint: DELETE /gmsRemoteAuth/RADIUS

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_RADIUS
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_radius_server():
    """
    Get RADIUS server config if it exists

    Endpoint: GET /gmsRemoteAuth/RADIUS

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_RADIUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update_radius(netReadPrivilege, netReadWritePrivilege, primaryHost, primaryKey, primaryPort, type, secondaryHost=None, secondaryKey=None, secondaryPort=None):
    """
    Create or update RADIUS server config

    Endpoint: POST /gmsRemoteAuth/RADIUS

    Parameters:
        netReadPrivilege (number, required): Read-Only Privilege
        netReadWritePrivilege (number, required): Read-Write Privilege
        primaryHost (string, required): Primary Host
        primaryKey (string, required): Primary Secret Key
        primaryPort (number, required): Primary Port
        secondaryHost (string, optional): Secondary Host
        secondaryKey (string, optional): Secondary Secret Key
        secondaryPort (number, optional): Secondary Port
        type (string, required): Authentication Type. e.g. PAP

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_RADIUS
    data = {}
    if netReadPrivilege is not None:
        data["netReadPrivilege"] = netReadPrivilege
    if netReadWritePrivilege is not None:
        data["netReadWritePrivilege"] = netReadWritePrivilege
    if primaryHost is not None:
        data["primaryHost"] = primaryHost
    if primaryKey is not None:
        data["primaryKey"] = primaryKey
    if primaryPort is not None:
        data["primaryPort"] = primaryPort
    if secondaryHost is not None:
        data["secondaryHost"] = secondaryHost
    if secondaryKey is not None:
        data["secondaryKey"] = secondaryKey
    if secondaryPort is not None:
        data["secondaryPort"] = secondaryPort
    if type is not None:
        data["type"] = type

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_currently_saml(id=None):
    """
    Get all currently configured SAML servers with serverId and it's configuration

    Endpoint: GET /gmsRemoteAuth/SAML

    Parameters:
        id (integer, optional): SAML server id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_SAMLR
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_new_saml(saml_config):
    """
    Create a new SAML server configuration

    Endpoint: POST /gmsRemoteAuth/SAML

    Parameters:
        saml_config (dict, required): samlObject with:
            Required:
                "idpEntityId": string - IdP Entity ID/ Issuer URL,
                "idpSingleSignOnServiceUrl": string - IdP Single Sign On(SSO) URL,
                "idpX509cert": string - IdP X.509 certificate,
                "issuer": string - IdP Issuer URL,
                "name": string - SAML server name,
                "spAssertionConsumerServiceUrl": string - Service provider endpoint to receive SAML Assertion,
                "usernameAttr": string - Attribute match for username in SAML Assertion
            Optional:
                "applianceAccessGroupAttr": string - Attribute match for RBAC appliance access group in SAML Assertion,
                "defaultRole": string - Default role for all SAML users,
                "idpSingleLogoutServiceUrl": string - Identity provider logout endpoint,
                "rolesAttr": string - Attribute match for RBAC roles in SAML Assertion,
                "spEntityId": string - Service provider entity ID,
                "spSingleLogoutServiceUrl": string - Service provider endpoint to process IdP initiated Logout,
                "spX509cert": string - Service provider's X.509 cert

    Expected Response Codes:
        200: No response was specified

    Example:
        config = {
            "name": "MySAML",
            "idpEntityId": "https://idp.example.com/entity",
            "idpSingleSignOnServiceUrl": "https://idp.example.com/sso",
            "idpX509cert": "-----BEGIN CERTIFICATE-----...",
            "issuer": "https://idp.example.com",
            "spAssertionConsumerServiceUrl": "https://gms.example.com/saml/acs",
            "usernameAttr": "email",
            "defaultRole": "read-only"
        }
        add_new_saml(config)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_SAMLR
    response = postGmsRestSession(url, saml_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_saml_server(id):
    """
    Delete SAML server configuration matched to the id

    Endpoint: DELETE /gmsRemoteAuth/SAML

    Parameters:
        id (integer, required): SAML server Id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_SAMLR
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def update_saml_servers(id, idpEntityId, idpSingleSignOnServiceUrl, idpX509cert, issuer, name, spAssertionConsumerServiceUrl, usernameAttr, applianceAccessGroupAttr=None, defaultRole=None, idpSingleLogoutServiceUrl=None, rolesAttr=None, spEntityId=None, spSingleLogoutServiceUrl=None, spX509cert=None):
    """
    Update SAML servers configuration matched to the server Id

    Endpoint: PUT /gmsRemoteAuth/SAML

    Parameters:
        id (integer, required): SAML server Id
        applianceAccessGroupAttr (string, optional): Attribute match for RBAC appliance access group in SAML Assertion
        defaultRole (string, optional): Default role for all SAML users (Specific role assignment for the user in Orchestrator/IdP overrides the default role).
        idpEntityId (string, required): IdP Entity ID/ Issuer URL
        idpSingleLogoutServiceUrl (string, optional): Identity provider logout endpoint to process Service provider initiated Logout
        idpSingleSignOnServiceUrl (string, required): IdP Single Sign On(SSO) URL
        idpX509cert (string, required): IdP X.509 certificate
        issuer (string, required): IdP Issuer URL
        name (string, required): SAML server name
        rolesAttr (string, optional): Attribute match for RBAC roles in SAML Assertion
        spAssertionConsumerServiceUrl (string, required): Service provider endpoint to receive SAML Assertion
        spEntityId (string, optional): Service provider entity ID
        spSingleLogoutServiceUrl (string, optional): Service provider endpoint to process Identity provider initiated Logout
        spX509cert (string, optional): Service provider's X.509 cert
        usernameAttr (string, required): Attribute match for username in SAML Assertion

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_SAMLR
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if applianceAccessGroupAttr is not None:
        data["applianceAccessGroupAttr"] = applianceAccessGroupAttr
    if defaultRole is not None:
        data["defaultRole"] = defaultRole
    if idpEntityId is not None:
        data["idpEntityId"] = idpEntityId
    if idpSingleLogoutServiceUrl is not None:
        data["idpSingleLogoutServiceUrl"] = idpSingleLogoutServiceUrl
    if idpSingleSignOnServiceUrl is not None:
        data["idpSingleSignOnServiceUrl"] = idpSingleSignOnServiceUrl
    if idpX509cert is not None:
        data["idpX509cert"] = idpX509cert
    if issuer is not None:
        data["issuer"] = issuer
    if name is not None:
        data["name"] = name
    if rolesAttr is not None:
        data["rolesAttr"] = rolesAttr
    if spAssertionConsumerServiceUrl is not None:
        data["spAssertionConsumerServiceUrl"] = spAssertionConsumerServiceUrl
    if spEntityId is not None:
        data["spEntityId"] = spEntityId
    if spSingleLogoutServiceUrl is not None:
        data["spSingleLogoutServiceUrl"] = spSingleLogoutServiceUrl
    if spX509cert is not None:
        data["spX509cert"] = spX509cert
    if usernameAttr is not None:
        data["usernameAttr"] = usernameAttr

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_tacacs_server():
    """
    Delete TACACS+ server config

    Endpoint: DELETE /gmsRemoteAuth/TACACS+

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_TACACS_PLUS
    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_tacacs_server():
    """
    Get TACACS+ server config if it exists

    Endpoint: GET /gmsRemoteAuth/TACACS+

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_TACACS_PLUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update_tacacs(primaryHost, primaryKey, primaryPort, type, secondaryHost=None, secondaryKey=None, secondaryPort=None):
    """
    Create or update TACACS+ server config

    Endpoint: POST /gmsRemoteAuth/TACACS+

    Parameters:
        primaryHost (string, required): Primary Host
        primaryKey (string, required): Primary Secret Key
        primaryPort (number, required): Primary Port
        secondaryHost (string, optional): Secondary Host
        secondaryKey (string, optional): Secondary Secret Key
        secondaryPort (number, optional): Secondary Port
        type (string, required): Authentication Type. e.g. CHAP

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_TACACS
    data = {}
    if primaryHost is not None:
        data["primaryHost"] = primaryHost
    if primaryKey is not None:
        data["primaryKey"] = primaryKey
    if primaryPort is not None:
        data["primaryPort"] = primaryPort
    if secondaryHost is not None:
        data["secondaryHost"] = secondaryHost
    if secondaryKey is not None:
        data["secondaryKey"] = secondaryKey
    if secondaryPort is not None:
        data["secondaryPort"] = secondaryPort
    if type is not None:
        data["type"] = type

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_light_versioned():
    """
    Get available light versioned login type

    Endpoint: GET /gmsRemoteAuth/type

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSREMOTEAUTH_TYPER
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

