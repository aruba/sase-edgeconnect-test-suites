import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledExternalBackhaulLocalDefaultRoute
]
class TestIpv6NonDefaultDisabledExternalBackhaulLocalDefaultRoute(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13744: check internal subnet table not match, external traffic on backhaul overlay works.
    There is a local default route only in SP1 route table.
    Flow detail 'internet flow' yes will appear, subnet field has ::/0 non local.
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
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                   }
                }
        self.configOverlay(data)
        self.enableNonDefaultRouteFeature()
        self.step.genStep("Withdraw the specific route on SP2(Not advertise to SP1)")
        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        time.sleep(10)
        self.addSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=('::/0'), internetFlowExp='Yes')

    def test_Ipv6NonDefaultDisabledExternalBackhaulLocalDefaultRoute(self):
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
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        time.sleep(30)

    def addSubnet(self):
        self.step.genStep(("Add local default route ::/0 on SP1."))
        if self.beyond8210:
            #spa_cmd = ["subnet ::/0",
            spa_cmd = [("subnet ::/0 segment Default nexthop %s") % self.vr5_g2,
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