import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_localAD10_remoteAD10
]

class test_ipv4_nonDefaultDisable_localAD10_remoteAD10(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13551:SP1 route table has local default route (AD: 10), remote default route(AD:10), compare metric number, pick the smaller metric number.
    author: zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254"#self.tb_params['wanem2-eth1']
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")
    def systemVxoaNonDefaultRouteTemp(self):
        self.configLabelsOnSP()
        #clean route
        spa_cmd = [(("no subnet 0.0.0.0/0")),"system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        spb_cmd = [(("no subnet 0.0.0.0/0")), "no subnet %s nexthop %s" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "system auto-subnet add-local-wan enable","system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.configACLPolicy()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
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

        self.step.genInfo("1.SP1 route table has local default route (AD: 10),Configuration->Admin Distance->Local =5")
        appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 10}, self.sps[0])
        self.step.genInfo((("2.Add a Routes to SP1 0.0.0.0/0 nexthop is empty select Advertise to Ecorg Peers")))
        spa_cmd = [(("subnet 0.0.0.0/0")),
                   (("subnet 0.0.0.0/0 advertize enable")),
                   (("subnet 0.0.0.0/0 advertize-bgp disable")),
                   (("subnet 0.0.0.0/0 advertize-ospf disable"))]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genInfo((("3.Add a Routes to SP2: 0.0.0.0/0 nexthop:empty Disabled the Automatically advertise local LAN subnets")))
        spb_cmd = [(("subnet 0.0.0.0/0")),
                   (("subnet 0.0.0.0/0 advertize enable")),
                   (("subnet 0.0.0.0/0 advertize-bgp disable")),
                   (("subnet 0.0.0.0/0 advertize-ospf disable")),
                   "system auto-subnet add-local-lan disable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.step.genInfo("4.Change the metric of local default route(AD: 10) to 49."
                          "The remote default route(AD:10) metric is 50")
        spa_cmd = [(("subnet 0.0.0.0/0 metric 49"))]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

        self.step.genInfo("5.Verify AD on SP1")
        self.step.genStep('Sleep 50s')
        time.sleep(50)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[0])
        entries = routeTable["subnets"]["entries"]
        self.step.genInfo("entries:%s" % entries)
        flag = 0
        for info in entries:
            if info["state"]["prefix"] == (('0.0.0.0/0')):
                self.step.genInfo("StateInfo:%s" % info["state"])
                if info["state"]["learnedFromIp"] == '':
                    if info["state"]["metric"] == 49:
                        flag = flag+1
                if info["state"]["learnedFromIp"] == self.sp2_wan0:
                    assert_equal(info["state"]["adminDistance"], 10)
                    assert_equal(info["state"]["metric"], 50)
                    flag = flag + 1
            else:
                pass
        assert_equal(flag, 2)

        self.sendPingTraffic()
        if self.beyond821:
            #self.getFlowFromSP1(subnetExp='0.0.0.0/0', wanroutingExp="Passthrough", SDWANExp='Internal')
            # Next hop ip is not cofigured in local default route. traffic hitting remote learned route on SP1
            self.getFlowFromSP1(subnetExp=(('0.0.0.0/0')), wanroutingExp=self.overlay_name, SDWANExp='Internal')
        else:
            #self.getFlowFromSP1(subnetExp='0.0.0.0/0', wanroutingExp="pass-through", SDWANExp='Internal')
            self.getFlowFromSP1(subnetExp=(('0.0.0.0/0')), wanroutingExp=self.overlay_name, SDWANExp='Internal')

    def test_ipv4_nonDefaultDisable_localAD10_remoteAD10(self):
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