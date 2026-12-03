import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


# Passthrough tunnel over ipv6 internet link is not supported so disabling this testcase - 20-oct-2022
pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledExternalBackhaulNoRouteBreakout,
    pytest.mark.skip()
]
class TestIpv6NonDefaultDisabledExternalBackhaulNoRouteBreakout(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13849: backhaul overlay has no route to go out, move down to break out locally.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name ="OTest"

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                   "localBreakout": {"primary": [],
                                                     "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}
                                   }
                }
        self.configOverlay(data)
        self.enableNonDefaultRouteFeature()
        self.step.genStep("Withdraw the specific route on SP2(Not advertise to SP1)")
        self.spsessions[1].execute("system auto-subnet add-local-wan disable")
        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(wanroutingExp='Passthrough_Internet', SDWANExp='External', internetFlowExp='Yes')
        # if self.beyond8210:
        #     self.getFlowFromSP1(wanroutingExp='Passthrough_Internet', SDWANExp='External', internetFlowExp='Yes')
        # else:
        #     self.getFlowFromSP1(wanroutingExp='pass-through', SDWANExp='External', internetFlowExp='Yes')

    def test_Ipv6NonDefaultDisabledExternalBackhaulNoRouteBreakout(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0844') + "/64")
            ],
            "nonDefaultRoutes": "false"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disable. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        time.sleep(60)
