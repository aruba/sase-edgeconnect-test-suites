import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_disable_notMatch_subnetTable_backupPTtunnel
]

class test_ipv4_disable_notMatch_subnetTable_backupPTtunnel(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13590:check internal subnet table not match, external traffic on break out locally works. Configed a primary and backup interface. Admin down primary, traffic forward out backup interface.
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
        self.configOverlay()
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

        self.step.genStep(("Add a Routes to SP2:" + lab_credentials.get('ip_1321') + "/24  nexthop:" + lab_credentials.get('ip_1320')))
        spb_cmd = ["subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize enable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-bgp disable" % (self.sp2Lan0_with_zero, self.vr3_g1),
                   "subnet %s nexthop %s interface lan0 advertize-ospf disable" % (self.sp2Lan0_with_zero, self.vr3_g1)]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
        #Check the flows is external flow and go through primary PT tunnels
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp="External", wanroutingExp="Passthrough_MPLS_")

        self.step.genStep("Bring down the primary PT tunnels,"
                          "Check the flows is external flow and go through backup PT tunnels")
        self.spsessions[0].execute("interface wan0 shutdown")
        time.sleep(30)
        self.sendPingTraffic()
        self.getFlowFromSP1(subnetExp=self.sp2Lan0_with_zero, SDWANExp="External", wanroutingExp="Passthrough_Internet")

    def test_ipv4_disable_notMatch_subnetTable_backupPTtunnel(self):
        self.systemVxoaNonDefaultRouteTemp()

    def configOverlay(self, data=""):
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'].upper(), self.overlay_name)
        self.tunnel_mpls = "to_%s_MPLS-MPLS" % self.sps[1]['name'].upper()
        self.tunnel_internet = "to_%s_Internet-Internet" % self.sps[1]['name'].upper()
        self.tunnel_overlay2 = "to_%s_%s" % (self.sps[0]['name'].upper(), self.overlay_name)
        self.tunnel_mpls2 = "to_%s_MPLS-MPLS" % self.sps[0]['name'].upper()
        self.tunnel_internet2 = "to_%s_Internet-Internet" % self.sps[0]['name'].upper()

        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.overlay_name, self.bonding_policy_map[str(self.bonding_policy)]))
        self.noIPSLAInOverlay()
        if (data==""):
            data = {"name": self.overlay_name, "match": {"acl": self.acl_name},
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": self.bonding_policy,
                    "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                                 "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]],
                                 },
                    "internetPolicy": {"policyList": ["local_breakout"], #"backhaul_via_overlay",
                                       "localBreakout": {
                                           "primary": ["1"],
                                           "backup": ["2"]}
                                       }
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=3))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3)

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
                       "system auto-subnet add-local-lan enable", (("no subnet 0.0.0.0/0"))]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

            spb_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable",
                       "no subnet %s nexthop %s interface lan0" % (self.sp2Lan0_with_zero,self.vr3_g1)]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()
            self.abortSendTrafficsByPing()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)