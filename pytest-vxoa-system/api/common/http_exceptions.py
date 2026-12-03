"""
HTTP Exception classes for REST API error handling.
Contains enhanced exception classes with detailed context formatting.
"""

import json
import urllib.error


class EnhancedHTTPException(Exception):
    """
    Enhanced HTTP exception with detailed context formatting.
    Self-contained error formatting similar to LoginFailureException.
    """
    def __init__(self, original_error, method=None, target=None, payload=None):
        # Store original HTTPError attributes
        self.url = getattr(original_error, 'url', None)
        self.code = getattr(original_error, 'code', None)
        self.msg = getattr(original_error, 'msg', None)
        self.hdrs = getattr(original_error, 'hdrs', None)
        self.fp = getattr(original_error, 'fp', None)
        
        # Store attributes for backward compatibility
        self.rest_method = method
        self.rest_target = target
        self.rest_payload = payload
        
        # Build enhanced error message with detailed context
        separator = "=" * 70
        error_parts = [
            "",
            separator,
            "REST API ERROR DETAILS",
            separator
        ]
        
        # HTTP Status
        if self.code and self.msg:
            error_parts.append(f"HTTP Status: {self.code} {self.msg}")
        
        # URL
        if self.url:
            error_parts.append(f"URL: {self.url}")
        
        # Method
        error_parts.append(f"Method: {method or 'N/A'}")
        
        # Target (appliance/GMS info)
        if target:
            error_parts.append(f"Target: {target}")
        
        # Payload
        if payload is not None:
            error_parts.append("\nRequest Payload:")
            try:
                if isinstance(payload, bytes):
                    payload_str = payload.decode('utf-8', errors='replace')
                elif isinstance(payload, dict):
                    payload_str = json.dumps(payload, indent=2)
                else:
                    payload_str = str(payload)
                error_parts.append(payload_str)
            except Exception as e:
                error_parts.append(f"<Unable to format payload: {e}>")
        
        # Response body
        try:
            if self.fp:
                response_body = self.fp.read()
                if isinstance(response_body, bytes):
                    response_body = response_body.decode('utf-8', errors='replace')
                if response_body:
                    error_parts.append("\nResponse Body:")
                    error_parts.append(response_body)
        except Exception as e:
            error_parts.append(f"\n<Unable to read response: {e}>")
        
        # Request headers
        if self.hdrs:
            error_parts.append("\nRequest Headers:")
            for key, value in self.hdrs.items():
                error_parts.append(f"  {key}: {value}")
        
        error_parts.append(separator)
        
        # Store the enhanced message
        self.enhanced_message = "\n".join(error_parts)
        
        # Call parent constructor
        super().__init__(self.enhanced_message)
    
    def __str__(self):
        return self.enhanced_message
