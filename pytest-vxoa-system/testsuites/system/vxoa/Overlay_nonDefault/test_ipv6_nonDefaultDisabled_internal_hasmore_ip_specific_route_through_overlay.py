import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledInternalHasmoreIpSpecificRouteThroughOverlay
]
class TestIpv6NonDefaultDisabledInternalHasmoreIpSpecificRouteThroughOverlay(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13718: TC-103:check internal subnet table match (hasmore specific destination ip entries <redacted-ip>/64 and source ip),
    SP1 has specific route match in route table, is internal traffic gp through overlay.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                   }
                }
        self.configOverlay(data)
        self.enableNonDefaultRouteFeature()
        self.addLanSiteRoute()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)

    def test_Ipv6NonDefaultDisabledInternalHasmoreIpSpecificRouteThroughOverlay(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0837') + "/64"),
                (lab_credentials.get('ip6_0854') + "/64"),
                (lab_credentials.get('ip6_0852') + "/64"),
            ],
            "nonDefaultRoutes": "False"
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
        time.sleep(50)

