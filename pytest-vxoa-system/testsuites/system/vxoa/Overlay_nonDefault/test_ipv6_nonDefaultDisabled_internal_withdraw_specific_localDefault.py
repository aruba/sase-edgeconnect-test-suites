import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledInternalWithdrawSpecificLocalDefault
]
class TestIpv6NonDefaultDisabledInternalWithdrawSpecificLocalDefault(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13721: TC106-107:check internal subnet table match, has specific route match in route table, traffic is going,
    withdraw the specific match route, SP1 route table has local default route,specific route back the route table.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name ="OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")
        self.subnet = re.search(r'\w+:\w+:\w+', self.tgb1).group() + ("::/48")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "overlayFallbackOption": "1", # 1:Passthrough; 3: drop
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],

                                   }
                }
        self.configOverlay(data)
        self.configNonDefaultRouteFeature()
        self.addSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)
        self.withDrawSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=('::/0'), wanroutingExp='pass-through')
        self.addBackSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)

    def test_Ipv6NonDefaultDisabledInternalWithdrawSpecificLocalDefault(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def configNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0837') + "/64"),
                "%s" % self.sp2Lan0_with_zero,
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
        time.sleep(50)

    def addSubnet(self):
        self.step.genStep(("Add specific route " + lab_credentials.get('ip6_0854') + "/64 on SP2 and advertise to SP1."))
        spb_cmd = ["subnet %s nexthop %s metric 50" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep(("Add local default route ::/0 with metric 20 on SP1."))
        if self.beyond8210:
            spa_cmd = [("subnet ::/0 nexthop " + lab_credentials.get('ip6_0851') + " metric 20"),
                       "rtmap default_rtmap_to_subsh 1 match matchstr prefix:::/0,src_proto:local",
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spa_cmd = [("subnet ::/0 nexthop " + lab_credentials.get('ip6_0851') + " metric 20"),
                       ("subnet ::/0 nexthop " + lab_credentials.get('ip6_0851') + " advertize disable"),
                       ("subnet ::/0 nexthop " + lab_credentials.get('ip6_0851') + " advertize-bgp disable"),
                       ("subnet ::/0 nexthop " + lab_credentials.get('ip6_0851') + " advertize-ospf disable")]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genStep("Wait for 65s.")
        time.sleep(65)

    def addBackSubnet(self):
        self.step.genStep(("Add specific route " + lab_credentials.get('ip6_0854') + "/64 on SP2 and advertise to SP1."))
        if self.beyond8210:
            spb_cmd = ["no rtmap default_rtmap_to_subsh 1"]
        else:
            spb_cmd = ["subnet %s nexthop %s advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 65s.")
        time.sleep(65)

    def withDrawSubnet(self):
        self.step.genStep(("Withdraw the specific match route " + lab_credentials.get('ip6_0854') + "/64 (not advertise to SP1)."))
        if self.beyond8210:
            spb_cmd = ["rtmap default_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local" % (self.sp2Lan0_with_zero),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spb_cmd = ["subnet %s nexthop %s advertize disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 65s.")
        time.sleep(65)


