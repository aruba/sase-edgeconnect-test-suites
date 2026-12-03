"""
EdgeConnect REST API wrapper modules.

This package contains framework-integrated wrapper functions for EdgeConnect
REST API endpoints, providing authentication, logging, retry logic, and error handling.

Modules:
    - bgp: BGP configuration and state management
    - ospf: OSPF configuration and state management
    - interface_labels: Interface labels configuration and management
"""

from . import bgp
from . import ospf
from . import interface_labels

__all__ = [
    'bgp',
    'ospf',
    'interface_labels',
]
