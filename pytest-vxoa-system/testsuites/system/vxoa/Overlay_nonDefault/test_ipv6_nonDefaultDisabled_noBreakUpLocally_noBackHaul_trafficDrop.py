import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledNoBreakOutLocallyNoBackHaulTrafficDrop
]
class TestIpv6NonDefaultDisabledNoBreakOutLocallyNoBackHaulTrafficDrop(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13728: check internal subnet table not match, is external traffic, no break up locally, no back haul overlay, traffic drop.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name ="OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                # "overlayFallbackOption": 3,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": [],
                                   "localBreakout": {
                                       "primary": []}
                                   }
                }
        self.configOverlay(data)
        self.configNonDefaultRouteFeature()
        self.disabledAddLocal()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(SDWANExp="External", wanroutingExp="Drop")

    def test_Ipv6NonDefaultDisabledNoBreakOutLocallyNoBackHaulTrafficDrop(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def disabledAddLocal(self):
        spa_cmd = ["system auto-subnet add-local-wan disabled",
                   "system auto-subnet add-local-lan disabled"]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        spb_cmd = ["system auto-subnet add-local-wan disabled",
                   "system auto-subnet add-local-lan disabled"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        time.sleep(10)

    def configNonDefaultRouteFeature(self):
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
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genStep("Sleep 60s.")
        time.sleep(60)


