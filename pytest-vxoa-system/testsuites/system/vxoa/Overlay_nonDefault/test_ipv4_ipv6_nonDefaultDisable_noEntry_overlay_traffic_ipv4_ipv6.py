import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_ipv6_nonDefaultDisable_noEntry_overlay_traffic_ipv4_ipv6,
    pytest.mark.skip()
]

class test_ipv4_ipv6_nonDefaultDisable_noEntry_overlay_traffic_ipv4_ipv6(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13638:internal subnet table has no entry, match everything, ipv4 and ipv6.
    author: zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254" #self.tb_params['wanem2-eth1']

    def systemVxoaNonDefaultRouteTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                # "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout"],  # "backhaul_via_overlay",
                                   "localBreakout": {
                                       "primary": []}
                                   }
                }
        self.configOverlay(data)

        subnet_data = {
                        "ipv4": [],
                        "ipv6": [],
                        "nonDefaultRoutes": "false"
                       }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)

        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            assert (" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        assert_equal(len(appAout1["ipv4"]), 0)
        assert_equal(len(appAout1["ipv6"]), 0)
        self.step.genInfo(" There is no entry in table.")

        self.step.genStep("3.Add route on sp2, advertize to sp1")
        spb_cmd = ["subnet %s nexthop %s metric 49" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp='Internal', wanroutingExp=self.overlay_name)
        self.sendPingTraffic(src_ip=(lab_credentials.get('ip6_0855')), pIpv6=True)
        self.getFlowFromSP1(subnetExp=("1e1a:7f98:1227:"), SDWANExp='Internal', wanroutingExp=self.overlay_name)

    def test_ipv4_ipv6_nonDefaultDisable_noEntry_overlay_traffic_ipv4_ipv6(self):
        self.systemVxoaNonDefaultRouteTemp()