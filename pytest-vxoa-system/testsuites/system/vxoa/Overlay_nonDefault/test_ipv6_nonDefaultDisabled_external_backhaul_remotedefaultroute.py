import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledExternalBackhaulRemoteDefaultRoute
]
class TestIpv6NonDefaultDisabledExternalBackhaulRemoteDefaultRoute(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13756: check internal subnet table not match, external traffic on backhaul overlay works.
    There is a remote default route only in SP1 route table.
    Flow detail 'internet flow' yes will appear, subnet field has ::/0 non local.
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

    def test_Ipv6NonDefaultDisabledExternalBackhaulRemoteDefaultRoute(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0844') + "/64")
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
        time.sleep(30)

    def addSubnet(self):
        self.step.genStep(("Add the destination subnet(::/0) from remote peer SP2 and advertise to local SP1."))
        spb_cmd = [("subnet ::/0"),
                   ("subnet ::/0 advertize enable"),
                   ("subnet ::/0 advertize-bgp disable"),
                   ("subnet ::/0 advertize-ospf disable")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 50s.")
        time.sleep(50)