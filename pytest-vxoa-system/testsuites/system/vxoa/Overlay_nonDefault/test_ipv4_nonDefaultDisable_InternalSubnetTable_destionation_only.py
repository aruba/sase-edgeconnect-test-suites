import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.Flowlib import *

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_InternalSubnetTable_destionation_only
]

class test_ipv4_nonDefaultDisable_InternalSubnetTable_destionation_only(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13576:The internal subnet table only has destination ip entry only, no source entry, flow detail 'internet flow' not shown.
    author:zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group()+".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group()+".0/24"
        self.step.genInfo("self.tgb1:%s" % self.tgb1)
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")
        #self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254"#self.tb_params['wanem2-eth1']

    def systemVxoaNonDefaultRouteTemp(self):
        self.connectGms()
        time.sleep(10)
        self.configLabelsOnSP()
        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                "backup": [],
                                },
                    "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                       "localBreakout": {
                                           "primary": []}
                                       }
                    }
        self.configOverlay(data)

        subnet_data = {
            "ipv4": [
                "%s" % self.sp2Lan0_with_zero, #<redacted-ip>
                #"%s" % self.sp1Lan0_with_zero  #<redacted-ip>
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
            assert_false(nondefault == False)
        self.step.genInfo("Wait 60s...")
        time.sleep(100)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_true(info in appAout1['ipv4'])
        self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")
        time.sleep(60)
        self.sendPingTraffic()
        if self.beyond821:
            self.getFlowFromSP1(wanroutingExp='Passthrough', SDWANExp='External')
        else:
            self.getFlowFromSP1(wanroutingExp='pass-through', SDWANExp='External')

    def test_ipv4_nonDefaultDisable_InternalSubnetTable_destionation_only(self):
        self.systemVxoaNonDefaultRouteTemp()