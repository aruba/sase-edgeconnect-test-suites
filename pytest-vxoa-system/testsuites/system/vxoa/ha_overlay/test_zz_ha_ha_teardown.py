import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common,
    pytest.mark.ha_overlay_tunnel_mini,
    pytest.mark.TestAAHAHATearDown
]
class TestZZHAHATearDown(SystemHAVXOAOverlayTemp, TestCase):
    """
    VXOA-47789: Unconfigure HA between two appliances and verify HA rules gone
    author: ytan
    """
    def init(self):
        pass

    def test_ZZHAHATearDown(self):
        a_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True,
            "license": {
              "ecMini": False,
              "ecPlus": False,
              "ecBoost": False,
              "ecBoostBW": 0
            }
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0860')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0865')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0864')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "auto",
                  "label": "1",
                  "maxBW": {
                    "outbound": "2000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ],
          "dpRoutes": []
        }
        c_deployment = {
          "sysConfig": {
            "mode": "router",
            "bonding": False,
            "tenG": False,
            "maxBW": "4000",
            "maxInBWEnabled": False,
            "maxInBW": "",
            "useMgmt0": False,
            "propagateLinkDown": False,
            "singleBridge": False,
            "inline": True
          },
          "modeIfs": [
            {
              "devNum": "rtr1",
              "ifName": "lan0",
              "ifSide": "lan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0861')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": "",
                  "wanSide": False,
                  "lanSide": True,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "4",
                  "maxBW": {},
                  "zone": 0,
                  "comment": ""
                }
              ]
            },
            {
              "devNum": "rtr2",
              "ifName": "wan0",
              "ifSide": "wan",
              "applianceIPs": [
                {
                  "ip": (lab_credentials.get('ip_0876')),
                  "mask": "24",
                  "subif": None,
                  "wanNexthop": (lab_credentials.get('ip_0875')),
                  "wanSide": True,
                  "lanSide": False,
                  "dhcp": False,
                  "harden": 0,
                  "behindNAT": "none",
                  "label": "2",
                  "maxBW": {
                    "outbound": "2000"
                  },
                  "zone": 0,
                  "comment": ""
                }
              ]
            }
          ]
        }
        self.step.genStep('Unconfigure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        time.sleep(20)
        self.step.genInfo("Verify inbound port forwarding rules gone after HA deployment unconfigured")

        self.spsessions[0].execute("no cli session paging enable")
        output = ""
        for i in range(10):
            output = self.spsessions[0].execute("show system dnat-rules")
            if (lab_credentials.get('ip_0865') + "/32") in output:
                time.sleep(5)
            else:
                break
        assert_false((lab_credentials.get('ip_0865') + "/32") in output)







