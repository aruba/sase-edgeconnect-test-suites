"""
REST API functions for remotelogreceiver

This module provides functions to interact with the Remotelogreceiver REST API endpoints.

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


def get_remote_log(receiverId=None):
    """
    Get a remote log receiver

    Endpoint: GET /remoteLogReceiver

    Parameters:
        receiverId (integer, optional): The valid id of the receiver to be deleted.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER
    query_params = []
    if receiverId is not None:
        query_params.append(f"receiverId={receiverId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_remote_log(receivers):
    """
    Add remote log receiver(s) with configuration provided in the request body

    Post body is an array of objects WITHOUT id field.
    
     Receiver Type Enum: HTTP(0), HTTPS(1), KAFKA(2), SYSLOG(3), WEBSOCKET(4) 
    
     Log Type Enum: AUDIT_LOG(0), ALARM(1) 
    
    WebsocketReceiverConfig:
     {
    "receiverType": integer,
    "enabled": boolean,
    "name": string,
    "logType": integer,
    "ipWhitelist": string
    }
     
    HTTP(S)ReceiverConfig:
     {
    "receiverType": integer,
    "enabled": boolean,
    "name": string,
    "logType": integer,
    "url": string
    }
     
    KAFKAProducerConfig:
     {
    "receiverType": integer,
    "enabled": boolean,
    "name": string,
    "logType": integer,
    "topic": string,
    "brokers": string,
    "acks": string,
    "retries": integer,
    "batchSize": integer,
    "bufferSize": integer,
    "lingerTime": integer
    }
     
    SYSLOGReceiverConfig:
     {
    "receiverType": integer,
    "enabled": boolean,
    "name": string,
    "logType": integer,
    "hostname": string,
    "port": integer,
    "protocol": integer,
    "customData": string,
    "auditFacility": integer,
    "alarmFacility": integer,
    "auditErrorSeverity": integer
     "auditDebugSeverity": integer,
    "auditInfoSeverity": integer,
    "alarmCriticalSeverity": integer,
    "alarmMajorSeverity": integer,
    "alarmMinorSeverity": integer,
    "alarmWarningSeverity": integer
    }
    

    Endpoint: POST /remoteLogReceiver

    Parameters:
        receivers (list): Array of receiver configuration objects (without id field)

    Request Body Schema:
        Array of receiver config objects. Type depends on receiverType:
        - HTTP/HTTPS (0,1): requires url
        - KAFKA (2): requires topic, brokers, acks, retries, batchSize, bufferSize, lingerTime
        - SYSLOG (3): requires hostname, port, protocol, facility, severity settings
        - WEBSOCKET (4): requires ipWhitelist

    Example:
        add_remote_log([
            {
                "receiverType": 0,
                "enabled": True,
                "name": "HTTP_SERVER01",
                "logType": 0,
                "url": "http://www.example.com"
            }
        ])

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER
    response = postGmsRestSession(url, receivers)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_remote_log(receivers):
    """
    Update remote log receiver(s) with data provided in the request body

    PUT request body is an array of objects with valid receiver ids.
     [
    {
     "id": 0,
     "receiverType": 0,
    "enabled": true,
    "name": "HTTP_SERVER01",
    "logType": 0,
    "url": "www.example.com"
    }
    ]

    Endpoint: PUT /remoteLogReceiver

    Parameters:
        receivers (list): Array of receiver configuration objects (with id field for updates)

    Request Body Schema:
        Array of receiver config objects with id:
        [
            {
                "id": integer (required for update),
                "receiverType": integer,
                "enabled": boolean,
                "name": string,
                "logType": integer,
                ... (other fields based on receiverType)
            }
        ]

    Example:
        update_remote_log([
            {
                "id": 1,
                "receiverType": 0,
                "enabled": True,
                "name": "HTTP_SERVER01_Updated",
                "logType": 0,
                "url": "http://www.example-updated.com"
            }
        ])

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER
    response = putGmsRestSession(url, receivers)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_remote_log(receiverId):
    """
    Delete a remote log receiver

    Endpoint: DELETE /remoteLogReceiver

    Parameters:
        receiverId (integer, required): The valid id of the receiver to be deleted.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER
    query_params = []
    if receiverId is not None:
        query_params.append(f"receiverId={receiverId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_to_all_websocket_receiver_connection_status():
    """
    To get all WebSocket receiver connection status

    Endpoint: GET /remoteLogReceiver/websocket/status

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER_WEBSOCKET_STATUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_latest_alarm(logType):
    """
    Get latest alarm or audit log event sequence id

    Endpoint: GET /remoteLogReceiver/sequenceId/latest

    Parameters:
        logType (string, required): 'alarm' for fetching latest alarm sequence id, 'auditlog' to fetch latest audit log sequence id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER_SEQUENCEID_LATEST
    query_params = []
    if logType is not None:
        query_params.append(f"logType={logType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_query_log(receiverId, id, logType):
    """
    To query specific log(s) with log type and sequence id(s) provided in the request body

    Endpoint: POST /remoteLogReceiver/subscribe

    Parameters:
        receiverId (integer, required): The valid id of the receiver.
        id (array, required)
        logType (integer, required): The type of log

    Returns:
        Response data and status code
    """
    url = GmsRestURL.REMOTELOGRECEIVER_SUBSCRIBE
    query_params = []
    if receiverId is not None:
        query_params.append(f"receiverId={receiverId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if id is not None:
        data["id"] = id
    if logType is not None:
        data["logType"] = logType

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
