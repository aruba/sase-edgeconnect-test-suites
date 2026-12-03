import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.Flowlib import *

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_more_specific_ip
]

class ipv4_nonDefaultDisable_InternalSubnetTable_more_specific_ip(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13552:check internal subnet table match (hasmore specific destination ip entries 10.18.136/24 and source 10.18.113/24), SP1 has specific route match in route table, is internal traffic gp through overlay.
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
                "overlayFallbackOption": 3, # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout"], #"backhaul_via_overlay",
                                   "localBreakout": {
                                       "primary": ["1"]}
                                   }
                }
        self.configOverlay(data)

        subnet_data = {
            "ipv4": [
                "%s" % self.sp2Lan0_with_zero, #<redacted-ip>
                "%s" % self.sp1Lan0_with_zero  #<redacted-ip>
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

        self.step.genStep(("Add a Routes to SP2:" + lab_credentials.get('ip_1321') + "/24  nexthop:" + lab_credentials.get('ip_1320')))
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, wanroutingExp=self.overlay_name)

    def test_ipv4_nonDefaultDisable_InternalSubnetTable_more_specific_ip(self):
        self.systemVxoaNonDefaultRouteTemp()