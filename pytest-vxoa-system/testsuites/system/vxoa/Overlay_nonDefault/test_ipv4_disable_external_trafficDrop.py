import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_mini,
    pytest.mark.test_ipv4_disable_external_trafficDrop
]

class test_ipv4_disable_external_trafficDrop(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13611:TC-29:check internal subnet table not match, is external traffic, no break up locally, no back haul overlay, traffic drop.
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
                "internetPolicy": {"policyList": [],
                                   "localBreakout": {
                                       "primary": []}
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

        #Check the flows, traffic is internet, policy dropped
        self.sendPingTraffic()
        self.getFlowFromSP1(SDWANExp="External", wanroutingExp="Drop")

    def test_ipv4_disable_external_trafficDrop(self):
        self.systemVxoaNonDefaultRouteTemp()