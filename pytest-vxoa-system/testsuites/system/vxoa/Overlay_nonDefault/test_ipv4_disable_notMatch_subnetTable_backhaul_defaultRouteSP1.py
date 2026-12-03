import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_disable_notMatch_subnetTable_backhaul_defaultRouteSP1
]

class test_ipv4_disable_notMatch_subnetTable_backhaul_defaultRouteSP1(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13600:TC06-33:check internal subnet table not match, external traffic on backhaul overlay works. There is a local default route only in SP1 route table. Flow detail 'internet flow' yes will appear, subnet field has 0.0.0.0/0 non local.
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
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],  # "local_breakout",
                                   "localBreakout": {
                                       "primary": ["1"]}
                                   }
                }
        self.configOverlay(data)
        subnet_data = {
            "ipv4": [
                "%s" % self.sp2Lan0_with_zero,  # tgb(des_ip network)
                "%s" % self.sp1Lan0_with_zero  # tga(src_ip network)
            ],
            "nonDefaultRoutes": "false"
        }
        #res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        #self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo(out1)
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
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_false(info in appAout1['ipv4'])
        self.step.genInfo("Ensure specific destination ip entries  and source ip entries not in the Internal Subnets")
        """
        self.step.genStep("Add a Routes to SP2:<redacted-ip>/24  nexthop:<redacted-ip>")
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        map(lambda x: self.spsessions[1].execute(x), spb_cmd)
        """
        self.step.genStep("Add one default route on remote appliance sp2 and advertise to sp1")
        spb_cmd = [("subnet 0.0.0.0/0"),
                   ("subnet 0.0.0.0/0 advertize enable"),
                   ("subnet 0.0.0.0/0 advertize-bgp disable"),
                   ("subnet 0.0.0.0/0 advertize-ospf disable")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        #Check the flows is internal traffic is go through overlay
        #Check flow details, the subnet filed should be 0.0.0.0/0 non local
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=("0.0.0.0"), wanroutingExp=self.overlay_name)

    def test_ipv4_disable_notMatch_subnetTable_backhaul_defaultRouteSP1(self):
        self.systemVxoaNonDefaultRouteTemp()