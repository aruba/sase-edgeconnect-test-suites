import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


# Passthrough tunnel over ipv6 internet link is not supported so disabling testcase - 20-oct-2022
pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledSourceEntryExternal,
    pytest.mark.skip()
]
class TestIpv6NonDefaultDisabledSourceEntryExternal(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13727: The internal subnet table only has source entry only, no destination entry, it is external flow.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + "::/64"
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + "::/64"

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
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                     "backup": []}
                                   }
                }
        self.configOverlay(data)
        self.configNonDefaultRouteFeature()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(wanroutingExp='Passthrough_MPLS', SDWANExp='External', internetFlowExp='Yes')
        # if self.beyond8210:
        #     self.getFlowFromSP1(wanroutingExp='Passthrough_MPLS', SDWANExp='External', internetFlowExp='Yes')
        # else:
        #     self.getFlowFromSP1(wanroutingExp='pass-through', SDWANExp='External', internetFlowExp='Yes')

    def test_Ipv6NonDefaultDisabledSourceEntryExternal(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def configNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                "%s" % self.sp1Lan0_with_zero,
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
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genStep("Sleep 60s")
        time.sleep(60)