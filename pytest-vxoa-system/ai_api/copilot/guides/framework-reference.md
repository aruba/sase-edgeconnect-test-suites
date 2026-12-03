# Framework Reference Guide

## Session Management

### ApplianceSession (CLI)
```python
from api.common.appliancecli import ApplianceSession

self.spsessions = [ApplianceSession(x) for x in self.sps]

# CLI commands (default mode)
version = self.spsessions[0].execute("show version")
tunnels = self.spsessions[0].execute("show tunnel summary")
```

### ApplianceSession (Shell)
```python
from api.common.appliancecli import applianceCliToShell

# Switch to shell mode (ONE TIME per session)
applianceCliToShell(self.spsessions[0])

# Execute shell commands
self.spsessions[0].execute("tunbug 7vd")
self.spsessions[0].execute("iperf -s -u -p 5001 &")
self.spsessions[0].execute("killall iperf")
```

### Virtual Router (VR) CLI
```python
# Template method (if inheriting from template)
def test_bgp_config(self):
    bgp_cmds = [
        'router bgp 200',
        'neighbor <redacted-ip> remote-as 100',
        'end'
    ]
    self.ConfigVR(bgp_cmds, VR=self.vrs[0])

# Direct execution
vr_session = self.vrs[0]['vr_sess']
vr_session.execute('config terminal')
vr_session.execute('router bgp 200')
vr_session.execute('end')
```

### Traffic Generator (TG)
```python
from api.common.apmgm_dependency import createTgSessions, closeTgSessions

# Create TG sessions
self.tgs = createTgSessions(['tga1', 'tga2'])

# Execute (NOTE: Use "tgsess" key!)
self.tgs[0]["tgsess"].execute("iperf -s -p 5001 &")
self.tgs[0]["tgsess"].execute("killall iperf")

# Cleanup
closeTgSessions(self.tgs)
```

### WANEM (WAN Emulator)
```python
from api.common.apmgm_dependency import createWanemCliSession, closeWanemCliSession

# Create session (NOTE: Direct object, no nested dict)
self.wanemsession = createWanemCliSession()

# Execute
self.wanemsession.execute("ifdown eth1")
self.wanemsession.execute("tc qdisc add dev eth1 root netem delay 100ms")
self.wanemsession.execute("ifup eth1")

# Cleanup
closeWanemCliSession(self.wanemsession)
```

---

## Helper Libraries

### Traffic Generation (generatetraffic.py)
```python
from api.common.generatetraffic import (
    createAllTgInfos,
    sendTrafficsOnPortsByIperf,
    abortSendTrafficsByIperf
)

# Create TG info dicts
all_tgs = createAllTgInfos()
server_tg = all_tgs[0]
client_tg = all_tgs[1]

# Send traffic (duration in MINUTES!)
sendTrafficsOnPortsByIperf(
    server_tg_infos=server_tg,
    client_tg_infos=client_tg,
    ports=["5001", "5002"],
    protocol='tcp',
    duration=3  # 3 minutes, NOT seconds!
)

# Cleanup
abortSendTrafficsByIperf(server_tg, client_tg)
```

### Flow Verification (Flowlib)
```python
from testsuites.system.common.Flowlib import Flowlib

flowlib = Flowlib()

# Get latest flow by IP and protocol
flow_id, flow_data = flowlib.get_latest_flow(
    appNum=1,
    ip1="<redacted-ip>",
    ip2="<redacted-ip>",
    protl='tcp'
)

# Via REST API
flow_id, seq = flowlib.latest_FlowID_rest(
    ip1="<redacted-ip>",
    ip2="<redacted-ip>",
    app=1
)
```

### OSPF Virtual Router (OSPF_VR_lib)
```python
from testsuites.system.common.OSPF_VR_lib import OSPF_VR_lib
from testsuites.system.common.TelnetTools import TelnetTools

# Create telnet connection
vr = self.vrs[0]
telnet = TelnetTools(vr['mgmt_addr'], vr['login'], vr['password'], 23)
telnet.TelnetOpen()

# Create OSPF helper
ospf_vr = OSPF_VR_lib()
ospf_vr.vrhandle = telnet

# Configure OSPF
ospf_cmds = [
    'router ospf 1',
    'network <redacted-ip> 0.0.0.255 area 0',
    'end'
]
ospf_vr.config_VR_OSPF(ospf_cmds)

# Parse routes
route_output = telnet.TelnetCommand("show ip route ospf")
parsed_routes = ospf_vr.parse_VR_route_ospf(route_output)

# Cleanup
telnet.TelnetClose()
```

**⚠️ DEPRECATED**: OSPF_SP_lib - Use ai_api/edgeconnect/ospf.py instead!

### Telnet Communication (TelnetTools)
```python
from testsuites.system.common.TelnetTools import TelnetTools

# Create instance
telnet = TelnetTools(
    IpAddr=vr['mgmt_addr'],
    UserName=vr['login'],
    PassWord=vr['password'],
    Port=23
)

# Open connection
telnet.TelnetOpen()

# Execute commands
version = telnet.TelnetCommand("show version")

# Execute list
cmds = ["config terminal", "interface Loopback0", "end"]
responses = telnet.TelnetList(cmds)

# Close
telnet.TelnetClose()
```

---

## REST API Framework Integration

### RestURL Constants
```python
from api.common.appliancerestsession import RestURL

# EdgeConnect endpoints
RestURL.BGP_CONFIG = "bgp/config/system"
RestURL.BGP_CONFIG_NEIGHBOR = "bgp/config/neighbor"
RestURL.VRF_BGP_CONFIG = "bgp/config/vrfs/%s/system"
RestURL.LOOPBACK = "virtualif/loopback"
```

### Helper Functions
```python
from api.common.appliancerestsession import (
    applianceGetBySp,
    appliancePostBySp,
    appliancePutBySp,
    applianceRestDeleteBySp
)

# GET request
data = applianceGetBySp(RestURL.BGP_CONFIG, appliance)

# POST request
config = {"asn": 100, "router_id": "<redacted-ip>"}
result = appliancePostBySp(RestURL.BGP_CONFIG, config, appliance)

# DELETE request
applianceRestDeleteBySp(RestURL.BGP_CONFIG_NEIGHBOR, appliance)
```

### GMS/Orchestrator Sessions
```python
from api.common.gmsrestsession import (
    GmsRestURL,
    getGmsRestSession,
    postGmsRestSession,
    deleteGmsRestSession
)

# GET zones
zones = getGmsRestSession(GmsRestURL.GMS_ZONES)

# POST overlay
overlay_data = {...}
postGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG, overlay_data)

# DELETE overlay
deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % overlay_id)
```

---

## Common API Imports

### EdgeConnect APIs
```python
# VRF Management
from ai_api.edgeconnect.vrf import (
    enable_vrf,
    add_segments,
    get_segment_id,
    get_segment_ids
)

# BGP
from ai_api.edgeconnect.bgp import (
    configure_bgp_system,
    add_bgp_neighbor,
    delete_all_bgp_neighbors
)

# Static Routes (⚠️ Current: camelCase, should be snake_case)
from ai_api.edgeconnect.local_subnets import (
    addStaticRoute,
    deleteAllStaticRoutes
)

# Loopback (⚠️ Current: camelCase, should be snake_case)
from ai_api.edgeconnect.loopback import (
    addLoopbackInterface,
    deleteAllLoopbackInterfaces
)

# Deployment
from ai_api.edgeconnect.deployment import (
    get_deployment,
    update_deployment
)
```

### GMS/Orchestrator APIs
```python
# Zones
from ai_api.gms.zones import (
    add_zones,
    get_zone_id_by_name,
    get_zone_ids_for_segments
)

# Interface Labels
from ai_api.gms.interface_labels import (
    add_interface_labels,
    get_wan_label_ids,
    get_lan_label_ids
)

# Overlays (BIO)
from ai_api.gms.overlays import (
    create_catchall_bio,
    get_overlay_by_name
)

# Overlay Association
from ai_api.gms.overlay_association import (
    apply_bio_to_appliances,
    remove_all_bio_associations
)
```

---

## Testbed Components

### Access Methods
```python
from api.common.globals import ApMgmGlobals

# Get testbed
self.testbed = ApMgmGlobals().getTestbed()

# Get all components
self.sps = self.testbed.SPs()      # EdgeConnect appliances
self.vrs = self.testbed.VRs()      # Virtual routers
self.tgs = self.testbed.TGs()      # Traffic generators
self.gms = self.testbed.GMSs()[0]  # Orchestrator (single)

# Get specific appliance
sp_by_suffix = ApMgmGlobals.getApplianceByIndex('a')  # Appliance ending in 'a'
first_sp = ApMgmGlobals.getAppliance()
second_sp = ApMgmGlobals.getOtherAppliance()
```

### Component Dict Structure
```python
appliance = {
    'name': 'autovrf4-ecva',
    'mgmt_addr': '<redacted-ip>',
    'login': 'admin',
    'password': '<redacted>',
    'role': 'spcli',
    'init_script': [...],
    'parameters': {...}
}
```

---

## Session Initialization Summary

| Session Type | Initialization | Usage |
|--------------|----------------|-------|
| ApplianceSession (CLI) | `ApplianceSession(appliance_dict)` | `session.execute("show version")` |
| ApplianceSession (Shell) | `ApplianceSession()` + `applianceCliToShell()` | `session.execute("iperf -s &")` |
| VR Session (CLI) | Auto in `self.vrs[0]['vr_sess']` | `self.ConfigVR(cmds, VR)` |
| TG Session | `createTgSessions(names)` | `tg["tgsess"].execute(cmd)` |
| WANEM Session | `createWanemCliSession(idx)` | `wanem.execute(cmd)` |

---

## Common Shell Commands

### ApplianceSession (Shell Mode)
```python
# Debug logging
self.spsessions[0].execute("tunbug 7vd")  # Enable verbose
self.spsessions[0].execute("tunbug 0")    # Disable

# iperf server
self.spsessions[0].execute("iperf -s -u -p 5001 &")

# iperf client
self.spsessions[0].execute("iperf -c <redacted-ip> -u -b 10M -t 60")

# Process management
self.spsessions[0].execute("killall iperf")
self.spsessions[0].execute("ps aux | grep iperf")

# Network debugging
self.spsessions[0].execute("tcpdump -i wan0 -c 100")
```

### VR CLI Commands
```python
# BGP
bgp_cmds = [
    'router bgp 200',
    'neighbor <redacted-ip> remote-as 100',
    'neighbor <redacted-ip> update-source Loopback0',
    'end'
]

# OSPF
ospf_cmds = [
    'router ospf 1',
    'network <redacted-ip> 0.0.0.255 area 0',
    'end'
]

# Static routes
route_cmds = [
    'ip route <redacted-ip> 255.255.0.0 <redacted-ip>',
    'end'
]

# Interface configuration
intf_cmds = [
    'interface Loopback0',
    'ip address <redacted-ip> 255.255.255.255',
    'no shutdown',
    'end'
]
```

### WANEM Commands
```python
# Interface control
wanemsession.execute("ifdown eth1")
wanemsession.execute("ifup eth1")

# Add latency
wanemsession.execute("tc qdisc add dev eth1 root netem delay 100ms")

# Add packet loss
wanemsession.execute("tc qdisc add dev eth1 root netem loss 5%")

# Remove impairments
wanemsession.execute("tc qdisc del dev eth1 root")

# Show configuration
wanemsession.execute("tc qdisc show dev eth1")
```

---

## Common Pitfalls

### ❌ Pitfall 1: Using RunCommand (doesn't exist)
```python
# ❌ WRONG
self.RunCommand(self.hub, "iperf -s &")

# ✅ CORRECT
applianceCliToShell(self.spsessions[0])
self.spsessions[0].execute("iperf -s &")
```

### ❌ Pitfall 2: Shell commands without applianceCliToShell
```python
# ❌ WRONG
self.spsessions[0].execute("iperf -s &")  # Fails in CLI mode

# ✅ CORRECT
applianceCliToShell(self.spsessions[0])
self.spsessions[0].execute("iperf -s &")
```

### ❌ Pitfall 3: Wrong TG access pattern
```python
# ❌ WRONG
self.tgs[0].execute("iperf -s &")  # AttributeError

# ✅ CORRECT
self.tgs[0]["tgsess"].execute("iperf -s &")
```

### ❌ Pitfall 4: Forgetting cleanup
```python
# ❌ WRONG - No cleanup
def test_traffic(self):
    self.spsessions[0].execute("iperf -s &")
    # Process keeps running!

# ✅ CORRECT
def tearDown(self):
    try:
        self.spsessions[0].execute("killall iperf")
    except:
        pass
```

### ❌ Pitfall 5: Passing session instead of appliance dict
```python
# ❌ WRONG
addStaticRoute(self.spsessions[0], subnet="<redacted-ip>/24")

# ✅ CORRECT
addStaticRoute(self.sps[0], subnet="<redacted-ip>/24")
```

### ❌ Pitfall 6: Traffic duration in seconds
```python
# ❌ WRONG - Duration in seconds (will timeout!)
sendTrafficsOnPortsByIperf(server_tg, client_tg, ["5001"], duration=120)  # 120 minutes!

# ✅ CORRECT - Duration in minutes
sendTrafficsOnPortsByIperf(server_tg, client_tg, ["5001"], duration=2)  # 2 minutes
```

---

## Cleanup Template

```python
def tearDown(self):
    """Cleanup after test."""
    # Kill iperf processes
    try:
        for session in self.spsessions:
            session.execute("killall iperf")
            session.execute("tunbug 0")
    except:
        pass
    
    # Close TG sessions
    if hasattr(self, 'tgs'):
        closeTgSessions(self.tgs)
    
    # Close telnet
    if hasattr(self, 'telnet'):
        self.telnet.TelnetClose()
    
    # Close WANEM
    if hasattr(self, 'wanemsession'):
        try:
            self.wanemsession.execute("tc qdisc del dev eth1 root")
        except:
            pass
        closeWanemCliSession(self.wanemsession)
```
