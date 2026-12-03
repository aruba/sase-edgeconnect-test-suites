import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault_ipv6,
    pytest.mark.nondefault_route_ipv6,
    pytest.mark.TestIpv6NonDefaultDisabledExternalBackhaulNoRouteBreakoutAdminDown
]
class TestIpv6NonDefaultDisabledExternalBackhaulNoRouteBreakoutAdminDown(SystemVxoaNonDefaultRouteIpv6Temp, TestCase):
    """
    GMS-13876: backhaul overlay has no route to go out, break out interface admin down, move to drop.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name ="OTest"
        self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + ("::/64")
        self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + ("::/64")

    def systemVxoaNonDefaultRouteIpv6Temp(self):
        self.configACLPolicy()
        self.configLabelsOnSP()
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                                     "backup": []}
                                   }
                }
        self.configOverlay(data)
        self.enableNonDefaultRouteFeature()
        self.disabledAddLocal()
        self.step.genStep("break out interface admin down")
        self.spsessions[0].execute("interface wan0 shutdown")
        time.sleep(10)
        self.sendPingTraffic()
        self.step.genStep("Verify flow details.")
        self.getFlowFromSP1(wanroutingExp='Drop', SDWANExp='External')

    def test_Ipv6NonDefaultDisabledExternalBackhaulNoRouteBreakoutAdminDown(self):
        self.systemVxoaNonDefaultRouteIpv6Temp()

    def enableNonDefaultRouteFeature(self):
        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv6": [
                (lab_credentials.get('ip6_0844') + "/64")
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
            raise AssertionError(" == NON DEFAULT ROUTE feature is enabled. Please check the reason. == ")
        time.sleep(30)
        
    def __rebootAppliance(self):
        self.step.genStep("Reboot appliance")
        self.spsessions[0].execute('wr m')
        self.spsessions[0].execute('reboot')
        self.step.genStep("Waiting for appliances to reboot")
        time.sleep(120)
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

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

            spa_cmd = ["no interface wan0 shutdown", "system auto-subnet add-local-wan enable",
                       "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

            spb_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            self.__rebootAppliance()
            self.abortSendTrafficsByPing()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


