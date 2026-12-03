import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultEnableSpecificRouteInternal
]
class TestIpv6NonDefaultEnableSpecificRouteInternal(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13765: TC-161:destination ip match route table, SP1 has specific route, it is internal.
    Flow detail, internet flow will not appear, subnet field has <redacted-ip>/64.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name ="OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "overlayFallbackOption": "1",
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                     "backup": []}
                                   }
                }
        self.configOverlay(data)
        self.configIPSLAInOverlay()
        self.enableNonDefaultRouteFeature()
        self.addLanSiteRoute()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp='Internal')

    def test_Ipv6NonDefaultEnableSpecificRouteInternal(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" ENABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0836') + "/16")
            ],
            "nonDefaultRoutes": "true"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == True:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is NOT enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is NOT enabled. Please check the reason. == ")
        time.sleep(50)

    def configIPSLAInOverlay(self):
        self.step.genStep("Config IPSLA in Overlay.")
        data = {
            #"enableIpslaRuleOrchestration": False
            "destination": lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0383')),
            "downThreshold": 10,
            "enableIpslaRuleOrchestration": True,
            "interval": 20,
            "keepAliveInterval": 1,
            "type": "ip-monitor",
            "upThreshold": 10
        }
        postGmsRestSession(GmsRestURL.GMS_IPSLA, data)
        time.sleep(30)

