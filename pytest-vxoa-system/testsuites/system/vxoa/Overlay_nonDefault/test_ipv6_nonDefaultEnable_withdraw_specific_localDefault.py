import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


# Passthrough tunnel over ipv6 internet link is not supported so disabling testcase - 20-oct-2022
pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultEnableWithDrawSpecificLocalDefault,
    pytest.mark.skip()
]
class TestIpv6NonDefaultEnableWithDrawSpecificLocalDefault(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13770: TC-164:destination ip match route table, SP1 has specific route, traffic continuously going, withdraw the specific route,
    SP1 has local default route, traffic change to External. Traffic go base on internet policy.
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
                "overlayFallbackOption": "1",  # 1:Passthrough 3:Drop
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
        self.addSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp='Internal')
        self.step.genStep("Withdraw the specific route(Not advertise to SP1)")
        if self.beyond8210:
            spb_cmd = ["rtmap default_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local" % (self.sp2Lan0_with_zero),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spb_cmd = ["subnet %s nexthop %s advertize disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 65s.")
        time.sleep(65)
        self.step.genStep(("Add default route ::/0 on SP1."))
        if self.beyond8210:
            spa_cmd = [("subnet ::/0"),
                       "rtmap default_rtmap_to_subsh 1 match matchstr prefix:::/0,src_proto:local",
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spa_cmd = [("subnet ::/0"),
                       ("subnet ::/0 advertize disable"),
                       ("subnet ::/0 advertize-bgp disable"),
                       ("subnet ::/0 advertize-ospf disable")]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genStep("Wait for 60s.")
        time.sleep(60)
        self.sendPingTraffic()
        self.step.genStep("Verify flow details again.")
        self.getFlowFromSP1(wanroutingExp='Passthrough')
        # if self.beyond8210:
        #     self.getFlowFromSP1(wanroutingExp='Passthrough')
        # else:
        #     self.getFlowFromSP1(wanroutingExp='pass-through')


    def test_Ipv6NonDefaultEnableWithDrawSpecificLocalDefault(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" ENABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0844') + "/64")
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
        self.step.genStep("Sleep 60s")
        time.sleep(60)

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
        time.sleep(50)

    def addSubnet(self):
        self.step.genStep(("Add the destination subnet(" + lab_credentials.get('ip6_0854') + "/64) from remote peer SP2 and advertise to local SP1."))
        spb_cmd = ["subnet %s nexthop %s metric 50" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 60s.")
        time.sleep(60)

