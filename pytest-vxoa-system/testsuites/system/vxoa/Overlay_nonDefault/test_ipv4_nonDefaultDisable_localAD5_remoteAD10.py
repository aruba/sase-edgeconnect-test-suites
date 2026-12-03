import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_mini,
    pytest.mark.test_ipv4_nonDefaultDisable_localAD5_remoteAD10
]

class ipv4_nonDefaultDisable_localAD5_remoteAD10(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13549:SP1 route table has local default route (AD: 5), remote default route(AD:10), traffic takes local default route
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
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                   "localBreakout": {
                                       "primary": []}
                                   },
                "overlayFallbackOption": "1",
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
        time.sleep(100)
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

        self.step.genInfo("1.SP1 route table has local default route (AD: 5),Configuration->Admin Distance->Local =5")
        appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 5}, self.sps[0])
        self.step.genInfo((("2.Add a Routes to SP1 0.0.0.0/0 nexthop is empty select Advertise to Ecorg Peers")))
        spa_cmd = [(("subnet 0.0.0.0/0")),
                   (("subnet 0.0.0.0/0 advertize enable")),
                   (("subnet 0.0.0.0/0 advertize-bgp disable")),
                   (("subnet 0.0.0.0/0 advertize-ospf disable"))]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genInfo((("3.Add a Routes to SP2: 0.0.0.0/0 nexthop:empty Disabled the Automatically advertise local LAN subnets")))
        spb_cmd = [(("subnet 0.0.0.0/0")),
                   (("subnet 0.0.0.0/0 advertize disable")),
                   (("subnet 0.0.0.0/0 advertize-bgp disable")),
                   (("subnet 0.0.0.0/0 advertize-ospf disable")),
                   "system auto-subnet add-local-lan disable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        """
        self.step.genInfo("Verify AD on SP2")
        routeTable = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[1])
        entries = routeTable["subnets"]["entries"]
        self.step.genInfo("entries:%s" % entries)
        flag = 0
        for info in entries:
            if info["state"]["prefix"] == '0.0.0.0/0':
                self.step.genInfo("info:%s" % info["state"])
                if info["state"]["learnedFromIp"] == self.sp1_wan0:
                    self.step.genInfo("learnedFromIp:%s" % info["state"]["learnedFromIp"])
                    assert_equal(info["state"]["adminDistance"],10)
                    flag = 1
        assert_equal(flag, 1)
        """
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=(('0.0.0.0/0')), SDWANExp='Internal Default-Route')

    def test_ipv4_nonDefaultDisable_localAD5_remoteAD10(self):
        self.systemVxoaNonDefaultRouteTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            subnet_data = {
                "ipv4": [
                    (lab_credentials.get('ip_2899') + "/16"),
                    (lab_credentials.get('ip_3021') + "/16"),

                ],
                "ipv6": [
                    (lab_credentials.get('ip6_0836') + "/16")
                ],
                "nonDefaultRoutes": "false"
            }
            res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
            appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 1}, self.sps[0])
            spa_cmd = [(("no subnet 0.0.0.0/0"))]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
            spb_cmd = [(("no subnet 0.0.0.0/0")), "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            self.abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)