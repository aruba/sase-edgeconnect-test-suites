import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledInternal512MatchOneOfTheIpv6Entries
]
class TestIpv6NonDefaultDisabledInternal512MatchOneOfTheIpv6Entries(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13723: has 512 ipv6 addresses in internal subnet table, match one of the ipv6 entries.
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
        self.enableNonDefaultRouteFeature()
        self.addLanSiteRoute()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)

    def test_Ipv6NonDefaultDisabledInternal512MatchOneOfTheIpv6Entries(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        fh = open(os.path.dirname(__file__)+"/ipv6data512new.txt", "r")
        ar1 = [self.sp2Lan0_with_zero]
        for i, line in enumerate(fh):
            if i < 511:
                line = line.replace('\n', '')
                line = line + "/128"
                ar1.append(line)
            else:
                pass
        fh.close()
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": ar1,

            "nonDefaultRoutes": "False"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo("total:%s" % len(out1['ipv6']))
        assert_equal(len(out1['ipv6']), 512)
        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        time.sleep(60)

