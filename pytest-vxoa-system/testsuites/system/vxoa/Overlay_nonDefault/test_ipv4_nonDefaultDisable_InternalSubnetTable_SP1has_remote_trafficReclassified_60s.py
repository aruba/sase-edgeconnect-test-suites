import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_InternetTraffic_SP1has_remote_trafficReclassified_60s
]

class ipv4_nonDefaultDisable_InternalSubnetTable_SP1has_remote_trafficReclassified_60s(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13583:TC08-09:check internal subnet table match, has specific route match in route table, traffic is going, withdraw the specific match route, SP1 route table has remote local default route, traffic re-classified with 60 second to be pass through
    author: zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254"#self.tb_params['wanem2-eth1']

    def systemVxoaNonDefaultRouteTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()

        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 3,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout"],  # "backhaul_via_overlay",
                                   "localBreakout": {
                                       "primary": ["2"]}
                                   }
                }
        self.configOverlay(data)

        subnet_data = {
            "ipv4": [
                "%s" % self.sp2Lan0_with_zero, #tgb(des_ip network)
                "%s" % self.sp1Lan0_with_zero  #tga(src_ip network)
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
            assert (" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genInfo("Wait 60s...")
        time.sleep(60)

        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_true(info in appAout1['ipv4'])
        self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")

        self.step.genStep(("1.Add a specific routes to SP1:" + lab_credentials.get('ip_1321') + "/24"))
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.sendPingTraffic()
        self.getFlowFromSP1(wanroutingExp=self.overlay_name)

        self.step.genStep(("2.Withdraw the specific match route " + lab_credentials.get('ip_1260') + "/24(tgb network) from sp1"))
        if self.beyond8210:
            spb_cmd = ["rtmap default_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local" % (self.sp2Lan0_with_zero),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spb_cmd = ["subnet %s nexthop %s interface lan0 advertize disable" % (self.sp2Lan0_with_zero,self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.step.genStep(("3.Add one default route(0.0.0.0/0) with higher priority than the system generated default route on remote appliance sp2 and advertise to sp1"))
        spb_cmd = [("subnet 0.0.0.0/0 metric 49"),
                   ("subnet 0.0.0.0/0 advertize enable"),
                   ("subnet 0.0.0.0/0 advertize-bgp disable"),
                   ("subnet 0.0.0.0/0 advertize-ospf disable")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genInfo("Wait 60s...")
        time.sleep(61)
        self.sendPingTraffic()
        #subnet 0.0.0.0 non-local, overlay
        self.getFlowFromSP1(subnetExp=('0.0.0.0/0'), wanroutingExp=self.overlay_name)

        self.step.genStep("4.Add back the specific match route(<redacted-ip>/24) back," "withdraw the remote default route(Not advertise to sp1)")
        if self.beyond8210:
            spb_cmd = ["no rtmap default_rtmap_to_subsh 1",
                       ("rtmap default_rtmap_to_subsh 1 match matchstr prefix:0.0.0.0/0,src_proto:local"),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                       "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                       ("subnet 0.0.0.0/0 advertize disable")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.step.genInfo("Wait 60s...")
        time.sleep(61)
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)

    def test_ipv4_nonDefaultDisable_InternalSubnetTable_SP1has_remote_trafficReclassified_60s(self):
        self.systemVxoaNonDefaultRouteTemp()