import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledInternalLocalAD5RemoteAD10TrafficTakesLocal
]
class TestIpv6NonDefaultDisabledInternalLocalAD5RemoteAD10TrafficTakesLocal(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13707: SP1 route table has local default route (AD: 5), remote default route(AD:10), traffic takes local default route.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "overlayFallbackOption": "3",  # 1:Passthrough 3:Drop
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                     "backup": []}
                                   }
                }
        self.configOverlay(data)
        self.enableNonDefaultRouteFeature()
        self.addSubnet()
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(subnetExp=('::/0'), wanroutingExp='Drop', SDWANExp='Internal')

    def test_Ipv6NonDefaultDisabledInternalLocalAD5RemoteAD10TrafficTakesLocal(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0836') + "/16"),
            ],
            "nonDefaultRoutes": "False"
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
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        time.sleep(50)

    def addSubnet(self):
        self.step.genStep("Configure admin distance on spa")
        appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 5}, self.sps[0])
        time.sleep(5)
        self.step.genStep("Configure admin distance on spb")
        appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 10}, self.sps[1])
        time.sleep(5)
        self.step.genStep(("Add the ::/0 on SP1."))
        #spa_cmd = ["subnet ::/0",
        spa_cmd = [("subnet ::/0 segment Default nexthop %s") % self.vr5_g2,
                   ("subnet ::/0 advertize enable"),
                   ("subnet ::/0 advertize-bgp disable"),
                   ("subnet ::/0 advertize-ospf disable")
                   ]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.step.genStep("Wait for 60s.")
        time.sleep(60)
        self.step.genStep("Disabled the Automatically advertise local LAN subnets")
        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        self.step.genStep(("Add the ::/0 on SP2."))
        if self.beyond8210:
            spb_cmd = [("subnet ::/0"),
                       "rtmap default_rtmap_to_subsh 1 match matchstr prefix:::/0,src_proto:local",
                       "rtmap default_rtmap_to_subsh 1 set setstr action:deny"
                       ]
        else:
            spb_cmd = [("subnet ::/0"),
                       ("subnet ::/0 advertize disable"),
                       ("subnet ::/0 advertize-bgp disable"),
                       ("subnet ::/0 advertize-ospf disable")
                       ]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        self.step.genStep("Wait for 60s.")
        time.sleep(60)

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
            appliancePostBySp(RestURL.ADMIN_DISTANCE, {"local": 1}, self.sps[1])
            spa_cmd = ["no rtmap default_rtmap_to_subsh 1"]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
            spb_cmd = ["no rtmap default_rtmap_to_subsh 1", "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            subnet = {
                "prefix": {

                }
            }
            res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[0])
            res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[1])
            self.abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

