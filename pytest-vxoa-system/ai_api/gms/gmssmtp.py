"""
REST API functions for gmssmtp

This module provides functions to interact with the Gmssmtp REST API endpoints.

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


def gets_smtp():
    """
    Gets SMTP details

    Endpoint: GET /gmsSMTP

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_used_set(emailAuthentication, emailSender, emailSsl, password, requireEmailVerification, server, smtpPort, userID):
    """
    used to set SMTP settings

    Endpoint: POST /gmsSMTP

    Parameters:
        emailAuthentication (boolean, required): boolean values for emailAuthentication
        emailSender (string, required): E-mail address used to send E-mails
        emailSsl (boolean, required): Enable or disable Enable SSL 
        password (string, required): E-mail server password
        requireEmailVerification (boolean, required): Verification required before sending email
        server (string, required): Address of the E-mail server
        smtpPort (integer, required): SMTP server port
        userID (string, required): ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP
    data = {}
    if emailAuthentication is not None:
        data["emailAuthentication"] = emailAuthentication
    if emailSender is not None:
        data["emailSender"] = emailSender
    if emailSsl is not None:
        data["emailSsl"] = emailSsl
    if password is not None:
        data["password"] = password
    if requireEmailVerification is not None:
        data["requireEmailVerification"] = requireEmailVerification
    if server is not None:
        data["server"] = server
    if smtpPort is not None:
        data["smtpPort"] = smtpPort
    if userID is not None:
        data["userID"] = userID

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_unverified_emails(email_addresses):
    """
    Delete unverified emails

    Delete unverified email addresses

    Endpoint: POST /gmsSMTP/delUnverifiedEmails

    Parameters:
        email_addresses (list, required): Array of email addresses to delete
            Example: ["user1@example.com", "user2@example.com"]

    Expected Response Codes:
        200: No response was specified

    Example:
        add_unverified_emails(["test@example.com", "admin@example.com"])

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP_DELUNVERIFIEDEMAILS
    response = postGmsRestSession(url, email_addresses)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_send_verification(address):
    """
    Send a verification email to an email address

    Endpoint: POST /gmsSMTP/sendVerificationEmail

    Parameters:
        address (string, required): the address to whom will the email be sent

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP_SENDVERIFICATIONEMAIL
    query_params = []
    if address is not None:
        query_params.append(f"address={address}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def send_used_send(emailRecepients, smtp):
    """
    used to send test mail

    Endpoint: POST /gmsSMTP/testEmail

    Parameters:
        emailRecepients (string, required): Test email address 
        smtp (object, required): Object containing values of SMPT user name, password, email server address etc..., 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP_TESTEMAIL
    data = {}
    if emailRecepients is not None:
        data["emailRecepients"] = emailRecepients
    if smtp is not None:
        data["smtp"] = smtp

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_unverified_email():
    """
    Get unverified email addresses

    Get all unverified email addresses from gms db

    Endpoint: GET /gmsSMTP/unverifiedEmails

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP_UNVERIFIEDEMAILS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_email_address_status(id):
    """
    verify an email address

    Endpoint: GET /gmsSMTP/verifyAddress

    Parameters:
        id (string, required): The secure random string in the verification email to identify an email address

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSMTP_VERIFYADDRESSP
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
