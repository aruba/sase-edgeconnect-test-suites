import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_ipv6_512_nonDefaultDisable_overlay_match_ipv4Entries
]

class test_ipv4_ipv6_512_nonDefaultDisable_overlay_match_ipv4Entries(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13642:has 512 ipv6 and 512 ipv4 in internal subnet table, match one of the ipv4 entries.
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
                # "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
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

        fh = open(os.path.dirname(__file__) + "/ipv4data512.txt", "r")
        ar1 = [(lab_credentials.get('ip_1299') + '/16')]
        for i, line in enumerate(fh):
            if i < 511:
                line = line.replace('\n', '')
                line = line + "/32"
                ar1.append(line)
            else:
                pass
        fh.close()

        ipv6fh = open(os.path.dirname(__file__)+"/ipv6data512new.txt", "r")
        ar2 = []
        for line in ipv6fh:
            line = line.replace("\n", "")
            line = line+"/128"
            ar2.append(line)
        subnet_data = {"ipv4": ar1,
                       "ipv6": ar2,
                       "nonDefaultRoutes": "false"
                       }
        ipv6fh.close()

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        self.step.genInfo("ipv4total:%s" % len(out1['ipv4']))
        assert_equal(len(out1['ipv4']), 512)
        self.step.genInfo("ipv6total:%s" % len(out1['ipv6']))
        assert_equal(len(out1['ipv6']), 512)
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

        self.step.genStep(("Add a Routes to SP2:" + lab_credentials.get('ip_1322') + "/24  nexthop:" + lab_credentials.get('ip_1320')))
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp='Internal', wanroutingExp=self.overlay_name)

    def test_ipv4_ipv6_512_nonDefaultDisable_overlay_match_ipv4Entries(self):
        self.systemVxoaNonDefaultRouteTemp()