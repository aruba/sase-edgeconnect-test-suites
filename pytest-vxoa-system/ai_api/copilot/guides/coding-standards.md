# Coding Standards Guide

## PEP 8 Compliance (MANDATORY)

### String Formatting

**Rule**: Use **f-strings** for all string formatting in Python 3.6+

```python
# ✅ CORRECT
message = f"Configure BGP on {appliance['name']}"
log_msg = f"Phase {phase}: Metric changed from {old} to {new}"

# ❌ WRONG
message = "Configure BGP on {}".format(appliance['name'])
message = "Configure BGP on %s" % appliance['name']
```

**Key Patterns**:
```python
# Dictionary access
f"Appliance {appliance['name']} at {appliance['ip']}"

# Format specifiers
f"Pi: {value:.2f}"          # 2 decimals
f"{name:>10}"               # Right-aligned
f"{number:05d}"             # Zero-padded

# Multi-line
message = (
    f"Configuration applied to {appliance['name']} "
    f"with segment {segment} and zone {zone}"
)
```

---

### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Module/Package | lowercase, underscores | `bgp_config.py`, `ai_api` |
| Class | CapWords (PascalCase) | `BgpNeighbor`, `TestSetup` |
| Function | snake_case | `get_routes()`, `add_neighbor()` |
| Variable | snake_case | `segment_id`, `is_enabled` |
| Constant | UPPER_CASE | `MAX_RETRIES`, `DEFAULT_AS` |
| Parameter | snake_case | `neighbor_ip`, `remote_as` |

```python
# ✅ CORRECT
def get_bgp_neighbors(self) -> dict:
    segment_id = 2
    return {"status": "success"}

class BgpConfiguration:
    MAX_RETRY_COUNT = 5

# ❌ WRONG
def getBgpNeighbors(self) -> dict:  # camelCase function
    segmentId = 2                    # camelCase variable
    return {"status": "success"}
```

---

### Code Layout

**Indentation**: 4 spaces (NO TABS)
```python
# ✅ CORRECT
def configure_bgp(appliance, asn, router_id):
    if asn > 0:
        config = {
            "asn": asn,
            "router_id": router_id
        }
        return config
    return None
```

**Line Length**: Max 100 characters (prefer 79-88)
```python
# ✅ CORRECT - Break long lines
def configure_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    local_interface: str,
    hold_time: int = 180
) -> dict:
    pass
```

**Blank Lines**:
- 2 blank lines before top-level classes/functions
- 1 blank line between methods
- Use sparingly inside functions for logical sections

---

### Import Organization

```python
# ✅ CORRECT: 3 groups, separated by blank lines

# 1. Standard library
import os
import sys
from typing import Dict, List, Optional

# 2. Third-party
import pytest
import requests

# 3. Local application
from api.common.gmsrestsession import getGmsRestSession
from ai_api.edgeconnect.bgp import configure_bgp_system
```

---

### Type Hints (REQUIRED)

```python
# ✅ CORRECT - All parameters and return type annotated
def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    local_interface: str,
    hold_time: int = 180,
    keepalive: int = 60,
    password: Optional[str] = None
) -> dict:
    """Add BGP neighbor configuration."""
    pass
```

---

### Docstrings (REQUIRED)

**5-Section Format**:
```python
def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int
) -> dict:
    """
    Add or update BGP neighbor configuration.
    
    Args:
        appliance: Appliance dict object with session
        neighbor_ip: IP address of the BGP peer
        remote_as: Remote Autonomous System Number (1-4294967295)
    
    Returns:
        dict: API response with status and configuration
    
    Raises:
        ValueError: If neighbor_ip format is invalid
    
    Example:
        >>> add_bgp_neighbor(
        ...     appliance=ecva,
        ...     neighbor_ip="<redacted-ip>",
        ...     remote_as=65100
        ... )
        {'status': 'success', ...}
    """
    pass
```

---

### Auto-Reject Patterns

**Copilot MUST auto-regenerate if code contains ANY of these**:

| Pattern | Issue |
|---------|-------|
| Random numbers in names | `add_neighbor262567()` |
| Spaces in names | `neighbors _list()` |
| Missing quotes in dict keys | `path_params[IP]` |
| `.format()` strings | Use f-strings |
| Generic `data: dict` parameter | Violates Approach 1 |
| Missing type hints | Not PEP 8 |
| No docstring | Not documented |

---

### Common Defaults

```python
# BGP
hold: int = 180
keepalive: int = 60
password: str = ""
enable: bool = True
next_hop_self: bool = False

# OSPF
hello_interval: int = 10
dead_interval: int = 40
priority: int = 1
passive: bool = False

# General
enabled: bool = True
description: str = ""
```

---

### Whitespace Conventions

```python
# ✅ CORRECT
spam(ham[1], {eggs: 2})
x = x * 2 - 1
dict_value = {'key': 'value'}

# Operators
i = i + 1
x = x*2 - 1  # Optional: emphasize precedence

# Keyword arguments - NO space around =
complex_function(real=3.0, imag=-4.5)

# Type hints
def greeting(name: str) -> str:
    pass
```

---

### Programming Recommendations

```python
# ✅ Use 'is' for None, True, False
if value is None:
    pass
if flag is True:
    pass

# ✅ Boolean checks
if items:           # Non-empty
    process(items)
if not items:       # Empty
    return

# ✅ String methods
if name.startswith('test'):
    pass

# ✅ isinstance() for type checks
if isinstance(value, str):
    process_string(value)

# ✅ List comprehensions (simple only)
segment_ids = [get_segment_id(seg) for seg in segments]

# ✅ Specific exceptions
try:
    result = risky_operation()
except ValueError as e:
    logging.error(f"Invalid value: {e}")
    raise
```

---

## Editor Configuration

**VS Code** (default): Tab → 4 spaces automatically
**PyCharm**: Settings → Code Style → Python → "Use tab character" = OFF
**Vim**: Add to `.vimrc`: `set expandtab tabstop=4 shiftwidth=4`

---

## Validation Checklist

Before presenting code, verify:
- ✅ f-strings (no `.format()` or `%`)
- ✅ snake_case functions, CapWords classes
- ✅ Type hints on all parameters
- ✅ Return type annotation
- ✅ 5-section docstring
- ✅ 4-space indentation
- ✅ Max 100 character lines
- ✅ Proper import organization
