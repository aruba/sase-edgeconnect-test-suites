# GitHub Copilot Instructions for REST API Function Generation

## 📚 Guide Index

**For detailed information, see**:
- [API Generation Guide](.github/guides/api-generation.md) - Mandatory workflows, generators, patterns
- [Test Generation Guide](.github/guides/test-generation.md) - Test structure, metadata, drivedata
- [Coding Standards](.github/guides/coding-standards.md) - PEP 8 rules, f-strings, naming
- [Framework Reference](.github/guides/framework-reference.md) - Sessions, helpers, imports
- [Quick Reference](.github/guides/quick-reference.md) - Cheat sheets, common patterns

---

## User Configuration (Fill Once)

```yaml
pytest-vxoa-system_path: /home/jenkins/git/pytest-vxoa-system_9.3_ai/pytest-vxoa-system
pytest-tools-lib_path: /home/jenkins/git/pytest-tools-lib
python: /home/jenkins/git/venv_pytest_python_3.8/bin/python
```

**Generator Scripts**:
- EdgeConnect: `ai_api/utils/generate_edgeconnect_api_modules.py`
- GMS/Orchestrator: `ai_api/utils/generate_gms_api_modules.py`

**Download Specs**:
- EdgeConnect: `ai_api/utils/download_swagger_edgeconnect.py`
- GMS: `ai_api/utils/download_swagger_gms.py`

---

## 🎯 Activation Triggers

| Trigger | Context | Example |
|---------|---------|---------|
| `[API]` | API Function Generation | `[API] - generate edgeconnect api files` |
| `[TEST]` | Test Case Generation | `[TEST] - create test for BGP neighbor` |

---

## 🚀 Quick Start for Users

### To Generate API Functions:

**Just type in chat**: `[API] - create edgeconnect bgp api`

**Copilot will automatically**:
1. 🤖 Ask you 3 simple questions (using interactive buttons):
   - Which API type? (EdgeConnect/GMS)
   - Use existing spec or download fresh?
   - Testbed name? (if downloading)
2. 📥 Download spec from testbed (if requested)
3. ⚙️ Run the generator script for you
4. ✅ Show you the results

**You don't need to**:
- ❌ Run any commands manually
- ❌ Know Python or script locations
- ❌ Understand the generator internals
- ❌ Remember command-line flags

**Copilot handles everything** - just answer the questions!

---

## API Generation Workflow

**When `[API]` detected:**

### 🔴 MANDATORY PRE-GENERATION WORKFLOW (MUST FOLLOW IN ORDER)

#### Step 1: ASK User for API Type (🚫 BLOCKING - Use ask_questions tool)
```
1️⃣ ASK: "Generate EdgeConnect or GMS/Orchestrator APIs?"
   - Options: "EdgeConnect" or "GMS/Orchestrator"
   - User MUST select one before proceeding
```

#### Step 2: ASK User for Spec Source (🚫 BLOCKING - Use ask_questions tool)
```
2️⃣ ASK: "Use existing OpenAPI spec or download from testbed?"
   - Option 1: "Use existing spec (ai_api/api_specs/[edgeconnect|orchestrator]_openapi_spec.json)"
     → Quick generation with cached spec
   - Option 2: "Download fresh spec from testbed first" (recommended)
     → Get latest API definitions from live appliance
   
   User MUST select one before proceeding
   
   If Option 2 selected → Continue to Step 3
   If Option 1 selected → Skip to Step 4
```

#### Step 3: ASK Testbed Name + RUN Download Script (🚫 BLOCKING - If download selected)
```
3️⃣ ASK: "Which testbed?"
   - Accept FREE TEXT INPUT for testbed name or appliance management IP
   - User MUST provide testbed name
   
   THEN RUN download script FIRST:
     python3 ai_api/utils/download_swagger_edgeconnect.py --testbed {TESTBED_NAME}
     # OR
     python3 ai_api/utils/download_swagger_gms.py --testbed {TESTBED_NAME}
   
   If download FAILS:
   - Offer fallback: "Download failed. Proceed with existing spec?"
```

#### Step 4: EXECUTE Generator (✅ ONLY after Steps 1-3 complete)
```
4️⃣ NOW execute generator:
   python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags {TAGS} --force
   # OR
   python3 ai_api/utils/generate_gms_api_modules.py --tags {TAGS} --force
```

#### Step 5: Generator Auto-Handles
- ✅ Check cache for changes (SHA256 hash tracking)
- ✅ Skip regeneration if no changes detected
- ✅ Generate API modules using framework pattern
- ✅ Validate syntax and PEP 8 compliance

#### Step 6: Present Results
- ✅ Show generator output
- ✅ Summarize what was generated (or skipped)
- ✅ Confirm framework integration

**⚠️ CRITICAL**: Do NOT skip to Step 4 without completing Steps 1-3!

**Generator provides**:
- Automatic caching (60x faster on subsequent runs)
- Framework integration (RestURL + helper functions)
- Consolidated utilities (building blocks + high-level helpers)
- Syntax validation and PEP 8 compliance

**Common Commands**:
```bash
# All tags
python3 ai_api/utils/generate_edgeconnect_api_modules.py

# Specific tags
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp,vrf,ospf

# Incremental (6x faster)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --incremental --force
```

---

## Test Generation Workflow

**When `[TEST]` detected:**

### 🔴 MANDATORY: Check Dependencies & Prompt Metadata

1. **Check API Dependencies**: Verify required modules exist
   - If missing: Offer to generate APIs first
   - If exists: Proceed

2. **Prompt for Metadata**:
   - Author (optional)
   - Supported version (optional)
   - Feature (auto-detect)
   - Category/Group (ask user, auto-fill if empty)
   - Suite location
   - Testbed name

3. **Generate Test**: Apply PEP 8, markers, f-strings

---

## Coding Standards (CRITICAL)

### String Formatting (MANDATORY)
```python
# ✅ CORRECT - Use f-strings
message = f"Configure BGP on {appliance['name']}"
log = f"Phase {phase}: Metric {old} → {new}"

# ❌ WRONG - .format() or %
message = "Configure BGP on {}".format(appliance['name'])
message = "Configure BGP on %s" % appliance['name']
```

### Naming Conventions
```python
# ✅ CORRECT
def get_bgp_neighbors(self) -> dict:  # snake_case function
    segment_id = 2                     # snake_case variable
    MAX_RETRIES = 5                    # UPPER_CASE constant

class BgpConfiguration:                # CapWords class
    pass
```

### Type Hints (REQUIRED)
```python
def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    enable: bool = True,
    password: Optional[str] = None
) -> dict:
    """Add BGP neighbor with full type hints."""
    pass
```

### Docstrings (5-Section Format)
```python
"""
Brief description.

Args:
    appliance: Appliance dict object
    neighbor_ip: IP address of peer

Returns:
    dict: API response

Example:
    >>> add_bgp_neighbor(ecva, "<redacted-ip>", 65100)
"""
```

---

## Framework Integration

### API Function Pattern
```python
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp
)

def add_bgp_neighbor(
    appliance: dict,
    neighbor_ip: str,
    remote_as: int,
    local_interface: str
) -> dict:
    """Add BGP neighbor."""
    config = {
        "self": neighbor_ip,
        "remote_as": remote_as,
        "lcl_interface": local_interface
    }
    url = RestURL.BGP_CONFIG_NEIGHBOR
    return appliancePostBySp(url, {neighbor_ip: config}, appliance)
```

### Test Pattern
```python
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_feature,
    pytest.mark.test_specific_name
]

class TestFeatureSetup(TestCase):
    """
    Test description.
    
    Test steps:
        1. Step one
        2. Step two
    
    Author: username
    Category/Group: Routing
    Feature: BGP VRF
    Supported version: <redacted-ip>+
    """
    
    def setUp(self):
        self.testbed = ApMgmGlobals().getTestbed()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        
        self.sps = self.testbed.SPs()
        self.ecva = self.sps[0]  # Descriptive names
    
    def init(self):
        # CRITICAL: drive_data returns lists!
        self.segments = self.drive_data['segments']
        self.bio = self.drive_data['BIO'][0]  # Must use [0]!
    
    def test_feature_setup(self):
        self.step.genStep("Configure feature")
        # Implementation
```

---

## Tag-Based Organization

**Rule**: Each OpenAPI tag → One Python module

```
OpenAPI tag: "bgp"         → ai_api/edgeconnect/bgp.py
OpenAPI tag: "routeMaps"   → ai_api/edgeconnect/route_maps.py
OpenAPI tag: "vrfZonesMap" → ai_api/edgeconnect/vrf_zones_map.py
OpenAPI tag: "zones"       → ai_api/gms/zones.py
```

Tag conversion: `camelCase` → `snake_case`

---

## Self-Validation (MANDATORY)

**Before presenting code, verify**:
- ✅ Python syntax valid (AST parse)
- ✅ f-strings only (no `.format()` or `%`)
- ✅ snake_case functions, CapWords classes
- ✅ Type hints on ALL parameters
- ✅ Return type annotation
- ✅ 5-section docstring
- ✅ Uses RestURL constants
- ✅ Pytest markers (tests only)
- ✅ No TODO comments

**If ANY fail → Auto-regenerate, don't show user**

---

## Auto-Reject Patterns

**Copilot MUST auto-regenerate if code contains**:

| Pattern | Issue |
|---------|-------|
| Random numbers in names | `add_neighbor262567()` |
| `.format()` or `%` formatting | Use f-strings |
| camelCase function names | Use snake_case |
| Missing type hints | Required |
| Missing docstring | Required |
| Hardcoded URLs | Use RestURL |
| Generic `data: dict` | Use Approach 1 (individual params) |
| Missing pytest markers | Tests only |

---

## Common Imports

```python
# API Functions
from ai_api.edgeconnect.vrf import add_segments, get_segment_ids
from ai_api.edgeconnect.bgp import configure_bgp_system, add_bgp_neighbor
from ai_api.gms.zones import add_zones, get_zone_ids_for_segments
from ai_api.gms.overlays import create_catchall_bio

# Framework
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.globals import ApMgmGlobals
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp
```

---

## Critical Patterns

### drivedata.csv Access
```python
# CRITICAL: Always returns lists!
segments = self.drive_data['segments']  # ['Red', 'Green']
bio = self.drive_data['BIO'][0]         # Must use [0]!
hub_ix = int(self.drive_data['hub_index'][0])  # Convert after [0]
```

### Name-to-ID Conversion
```python
# Segments
segment_ids = get_segment_ids(["Red", "Green"])

# Zones (SEGMENT-SPECIFIC!)
zone_ids = get_zone_ids_for_segments(
    ["TRUSTED", "UNTRUSTED"],
    ["Red", "Green"]
)  # Different IDs per segment!

# Labels
label_ids = get_wan_label_ids(["MPLS1", "INET1"])
```

### Session Management
```python
# ApplianceSession (CLI)
self.spsessions = [ApplianceSession(x) for x in self.sps]
version = self.spsessions[0].execute("show version")

# ApplianceSession (Shell) - Call applianceCliToShell ONCE
applianceCliToShell(self.spsessions[0])
self.spsessions[0].execute("iperf -s &")

# TG (NOTE: Use "tgsess" key!)
self.tgs[0]["tgsess"].execute("iperf -s &")

# VR
self.ConfigVR(['router bgp 200', 'end'], VR=self.vrs[0])
```

---

## Quick Reference

**API Generation**:
```bash
# Generate with questions workflow
[API] - generate edgeconnect api files

# Direct command (after configuration)
python3 ai_api/utils/generate_edgeconnect_api_modules.py --tags bgp,vrf --force
```

**Test Generation**:
```bash
# Generate with metadata prompts
[TEST] - create test for BGP neighbor configuration
```

**Validation**:
- All new code uses f-strings
- Functions: snake_case, type hints, 5-section docstring
- Tests: CapWords class, pytest markers, step logging
- No hardcoded URLs (use RestURL constants)

---

## Project Structure

```
pytest-vxoa-system_path/
├── ai_api/
│   ├── edgeconnect/      # EdgeConnect API modules
│   ├── gms/              # Orchestrator API modules
│   ├── api_specs/        # OpenAPI specifications
│   └── utils/            # Generator scripts
└── testsuites/system/vxoa/
    └── {feature}/
        ├── drivedata.csv
        ├── test_00_aa_setup_{feature}.py
        └── test_zz_teardown_{feature}.py

pytest-tools-lib/
└── testbed_json/testbed_files/
    └── {testbed}.json
```

---

## For More Details

**See detailed guides**:
- **API workflows**: [api-generation.md](.github/guides/api-generation.md)
- **Test patterns**: [test-generation.md](.github/guides/test-generation.md)
- **PEP 8 rules**: [coding-standards.md](.github/guides/coding-standards.md)
- **Framework reference**: [framework-reference.md](.github/guides/framework-reference.md)
- **Cheat sheets**: [quick-reference.md](.github/guides/quick-reference.md)

---

## Enforcement Summary

**When user triggers `[API]` or `[TEST]`:**

1. ✅ Execute mandatory workflow (questions/metadata)
2. ✅ Apply all coding standards automatically
3. ✅ Self-validate before presenting
4. ✅ Auto-reject if patterns violated
5. ✅ Present quality report confirming compliance

**User does NOT need to:**
- ❌ Remind about PEP 8
- ❌ Ask for type hints
- ❌ Request validation
- ❌ Specify naming conventions

**All standards applied automatically through mandatory workflows.**
