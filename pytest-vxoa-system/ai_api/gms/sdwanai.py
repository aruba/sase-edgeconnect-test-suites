"""
REST API functions for sdwanai

This module provides functions to interact with the Sdwanai REST API endpoints.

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


def add_query_sd(question=None, chat_id=None, msg_id=None, tool_result=None):
    """
    Query the SD-WAN AI assistant

    Endpoint: POST /sdwanai/search

    Parameters:
        question (string, optional): The natural language question to ask the AI
        chat_id (string, optional): Chat ID for tracking conversation session. Required when tool_result is present
        msg_id (string, optional): Message ID for tracking message continuation context. Required when tool_result is present
        tool_result (object, optional): Results from tool execution

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_SEARCH
    data = {}
    if question is not None:
        data["question"] = question
    if chat_id is not None:
        data["chat_id"] = chat_id
    if msg_id is not None:
        data["msg_id"] = msg_id
    if tool_result is not None:
        data["tool_result"] = tool_result

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_stop_query(job_id):
    """
    Stop query for AI response

    Endpoint: POST /sdwanai/stop

    Parameters:
        job_id (string, required): Streaming job id to stop

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_STOP
    data = {}
    if job_id is not None:
        data["job_id"] = job_id

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def send_submit_feedback(job_id, feedback_type, comment=None):
    """
    Submit feedback on an AI response

    Submits user feedback for a specific AI response. Feedback helps improve the quality of AI responses.

    Endpoint: POST /sdwanai/feedback

    Parameters:
        job_id (string, required): The unique ID of the job being rated
        feedback_type (string, required): The type of feedback (e.g., 'positive', 'negative')
        comment (object, optional): Optional comment explaining the feedback

    Expected Response Codes:
        200: Feedback submitted successfully
        400: Missing required fields or no active chat session found
        401: Invalid or expired session
        500: Internal server error processing the request

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_FEEDBACK
    data = {}
    if job_id is not None:
        data["job_id"] = job_id
    if feedback_type is not None:
        data["feedback_type"] = feedback_type
    if comment is not None:
        data["comment"] = comment

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_chat_history():
    """
    Get chat history logs

    Retrieves the chat history logs for the current user's active chat session.

    Endpoint: GET /sdwanai/chat/logs

    Expected Response Codes:
        200: Chat history logs for the current user's active chat session
        400: No active chat session found
        401: Invalid or expired session
        500: Internal server error processing the request

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_CHAT_LOGS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_context_chat():
    """
    Clear context for current chat session

    Clears context by removing the chat ID from the current chat session.

    Endpoint: POST /sdwanai/context/clear

    Expected Response Codes:
        200: Cleared Context successfully
        400: No active chat session found
        401: Invalid or expired session
        500: Internal server error processing the request

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_CONTEXT_CLEAR
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def is_SaseCopilot_enabled():
    """
    Get enable SASE copilot

    Retrieves the chat history logs for the current user's active chat session.

    Endpoint: GET /sdwanai/enableSaseCopilot

    Expected Response Codes:
        200: Chat history logs for the current user's active chat session
        400: No active chat session found
        401: Invalid or expired session
        500: Internal server error processing the request

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SDWANAI_ENABLESASECOPILOT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

