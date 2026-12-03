import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_InternalSubnetTable_only10
]

class ipv4_nonDefaultDisable_InternalSubnetTable_only10(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13548:Check internal subnet table match (only has destination ip entries 10/8), SP1 has specific route match in route table, is internal traffic go through overlay, verification subnet field in flow detail
    author: zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254"#self.tb_params['wanem2-eth1']

    def systemVxoaNonDefaultRouteTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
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
                (lab_credentials.get('ip_0449') + "/8")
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
        tmp_data = []
        for info in subnet_data["ipv4"]:
            tmp_data.append(info in appAout1['ipv4'])
        for tmp in tmp_data:
            self.step.genInfo(tmp)
            assert_true(tmp)
        self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")

        self.step.genStep("1.SP1 has specific route match in route table.(Add tgb1 subnet to SP2)")
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name, SDWANExp="Internal")

        self.step.genStep(("2.Repeat to test:Add a Routes to SP1:0.0.0.0/0  nexthop:" + lab_credentials.get('ip_0805') + "(which is not the MPLS1 interface nexthop to SP2"))
        if self.beyond8210:
            spa_cmd = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.wanem2_IP1,
                       ("rtmap default_rtmap_to_subsh 1 match matchstr prefix:0.0.0.0/0,src_proto:local"),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
            spb_cmd = ["rtmap default_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local" % (self.sp2Lan0_with_zero),
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"]
        else:
            spa_cmd = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.wanem2_IP1,
                       ("subnet 0.0.0.0/0 nexthop %s interface wan1 advertize disable") % self.wanem2_IP1,
                       ("subnet 0.0.0.0/0 nexthop %s interface wan1 advertize-bgp disable") % self.wanem2_IP1,
                       ("subnet 0.0.0.0/0 nexthop %s interface wan1 advertize-ospf disable") % self.wanem2_IP1]
            spb_cmd = ["subnet %s nexthop %s interface lan0 advertize disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        #Disabled the Automatically advertise local LAN subnets on SP2
        #spb_cmd = "system auto-subnet add-local-lan disable"  #Don't have VR
        #self.spsessions[1].execute(spb_cmd)
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        time.sleep(60)
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=('0.0.0.0/0'))

        self.step.genStep(("3.Del the Routes in SP1:0.0.0.0/0, add a Routes on SP2:0.0.0.0/0  nexthop:empty"))
        spa_cmd = ("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.wanem2_IP1
        self.spsessions[0].execute(spa_cmd)

        spb_cmd = [("subnet 0.0.0.0/0"),
                   ("subnet 0.0.0.0/0 advertize enable"),
                   ("subnet 0.0.0.0/0 advertize-bgp disable"),
                   ("subnet 0.0.0.0/0 advertize-ospf disable"),
                   "system auto-subnet add-local-lan disable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        time.sleep(50)
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=('0.0.0.0/0'), wanroutingExp=self.overlay_name)

    def test_ipv4_nonDefaultDisable_InternalSubnetTable_only10(self):
        self.systemVxoaNonDefaultRouteTemp()