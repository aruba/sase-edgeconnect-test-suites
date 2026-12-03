import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_noInternetSubnet_backhaulOverlay_moveto_locally
]

class test_ipv4_noInternetSubnet_backhaulOverlay_moveto_locally(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13617:TC-38:backhaul overlay has no route to go out, move down to break out locally.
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
        #break out local with ip sla configured, select MPLS1 as primary interface
        data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                "bondingPolicy": self.bonding_policy,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [],
                             },
                "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                   "localBreakout": {
                                       "primary": ["1"]}
                                   }
                }
        self.configOverlay(data)
        self.step.genStep("Config ip-sla,wait 60s...")
        tmpIpsla = {
            #"destination": lab_credentials.get('ipsla_host') + ",<redacted-ip>,<redacted-ip>",
            "destination": self.vr7_g1,
            "downThreshold": 10,
            "enableIpslaRuleOrchestration": True,
            "interval": 20,
            "keepAliveInterval": 1,
            "type": "ip-monitor",
            "upThreshold": 10
        }
        postGmsRestSession(GmsRestURL.GMS_IPSLA, tmpIpsla)

        subnet_data = {
            "ipv4": [
                "%s" % self.sp2Lan0_with_zero,  # tgb(src_ip network)
                "%s" % self.sp1Lan0_with_zero  # tga(src_ip network)
            ],
            "nonDefaultRoutes": "false"
        }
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
        self.step.genInfo("Ensure specific destination ip entries and source ip entries not in the Internal Subnets")

        #Check the flows is external flow and go through PT tunnels
        """
        Check the flows, traffic is internet, goes passthrough via MPLS1 interface
        Internet flow Yes
        """
        self.sendPingTraffic(self.vr7_g1)
        self.getFlowFromSP1(client=self.vr7_g1, internetFlowExp="Yes", wanroutingExp="Passthrough_MPLS")

    def test_ipv4_noInternetSubnet_backhaulOverlay_moveto_locally(self):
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

            spa_cmd = ["system auto-subnet add-local-wan enable",
                       "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

            spb_cmd = ["system auto-subnet add-local-wan enable",
                       "system auto-subnet add-local-lan enable"]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            self.noIPSLAInOverlay()
            tmp = getGmsRestSession(GmsRestURL.GMS_IPSLA)
            if ("enableIpslaRuleOrchestration" in tmp)==True:
                self.noIPSLAInOverlay()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            self.abortSendTrafficsByPing()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)