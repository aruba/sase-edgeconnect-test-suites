import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_mini,
    pytest.mark.test_ipv4_ipv6_nonDefaultDisable_ipv6Entry_noipv4_matchipv4
]

class test_ipv4_ipv6_nonDefaultDisable_ipv6Entry_noipv4_matchipv4(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13635:TC-44:internal subnet table has ipv6 entry, but no ipv4 entry, all ipv4 traffic will match as internal, treat it as empty table.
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
                "internetPolicy": {"policyList": ["local_breakout"],  # "backhaul_via_overlay",
                                   "localBreakout": {
                                       "primary": ["1"]}
                                   }
                }
        self.configOverlay(data)
        fh = open(os.path.dirname(__file__) + "/ipv6data512new.txt", "r")
        ar1 = []
        for i, line in enumerate(fh):
            line = line.replace('\n', '')
            line = line + "/32"
            ar1.append(line)
        fh.close()

        subnet_data = {
                        "ipv4": [],
                        "ipv6": ar1,
                        "nonDefaultRoutes": "false"
                       }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)

        nondefault = out1['nonDefaultRoutes']
        self.step.genInfo("the nondefault : %s" % nondefault)
        if nondefault == False:
            self.step.genInfo(" NON DEFAULT ROUTE feature is disabled. ")
        else:
            self.step.genInfo(" NON DEFAULT ROUTE feature is enabled. ")
            assert (" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        self.step.genInfo("Wait 60s...")
        time.sleep(100)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        assert_equal(len(appAout1["ipv4"]), 0)
        assert_equal(len(appAout1["ipv6"]), 512)
        self.step.genInfo(" There is no entry in table.")

        self.sendPingTraffic()
        #The flow is going passthrough Passthrough_MPLS1_test
        #Flow details doesn't have Internet Flow:Yes displayed
        if self.beyond8210:
            self.getFlowFromSP1(wanroutingExp="Passthrough")
        else:
            self.getFlowFromSP1(wanroutingExp="pass-through")

    def test_ipv4_ipv6_nonDefaultDisable_ipv6Entry_noipv4_matchipv4(self):
        self.systemVxoaNonDefaultRouteTemp()