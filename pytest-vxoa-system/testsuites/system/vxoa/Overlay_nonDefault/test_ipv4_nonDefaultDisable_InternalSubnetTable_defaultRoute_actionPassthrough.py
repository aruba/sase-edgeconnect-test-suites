import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.Flowlib import *

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_defaultRoute_actionPassthrough
]

class ipv4_nonDefaultDisable_InternalSubnetTable_defaultRoute_actionPassthrough(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13553:check internal subnet table match(hasmore specific destination ip entries 10.18.136/24 and source 10.18.113/24), SP1 has local default route match in route table, is internal traffic go through pass through (peer unavailable action).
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
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 1,   #1-Pass through, 3-Drop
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
            assert_false(nondefault == False)
        self.step.genInfo("Wait 60s...")
        time.sleep(100)
        appAout1 = applianceGet(RestURL.INTERNALSUBNETS2)
        self.step.genInfo(appAout1['ipv4'])
        self.step.genInfo(subnet_data["ipv4"])
        for info in subnet_data["ipv4"]:
            assert_true(info in appAout1['ipv4'])
        self.step.genInfo(" appliance A is synchronized with gms Check from appliance RESTapi. ")

        spa_cmd = [(("subnet 0.0.0.0/0")),
                   (("subnet 0.0.0.0/0 advertize enable")),
                   (("subnet 0.0.0.0/0 advertize-bgp disable")),
                   (("subnet 0.0.0.0/0 advertize-ospf disable"))]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.spsessions[1].execute("system auto-subnet add-local-lan disable")
        time.sleep(60)
        self.sendPingTraffic()
        if self.beyond821:
            self.getFlowFromSP1(wanroutingExp='Passthrough')
        else:
            self.getFlowFromSP1(wanroutingExp='pass-through')

    def test_ipv4_nonDefaultDisable_InternalSubnetTable_defaultRoute_actionPassthrough(self):
        self.systemVxoaNonDefaultRouteTemp()

    def configOverlay(self, data=""):
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()

        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                "backup": [],
                                },
                    "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                       "localBreakout": {
                                           "primary": []}
                                       }
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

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
            spa_cmd = (("no subnet 0.0.0.0/0"))
            self.spsessions[0].execute(spa_cmd)
            spb_cmd = (("no subnet 0.0.0.0/0"))
            self.spsessions[1].execute(spb_cmd)
            spb_cmd = "system auto-subnet add-local-lan enable"
            self.spsessions[1].execute(spb_cmd)

            self.abortSendTrafficsByPing()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)