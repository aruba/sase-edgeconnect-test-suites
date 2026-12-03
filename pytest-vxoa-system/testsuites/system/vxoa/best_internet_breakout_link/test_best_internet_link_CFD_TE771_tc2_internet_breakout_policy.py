import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.CFD_TE_771,
    pytest.mark.test_best_internet_link_CFD_TE771_tc2_internet_breakout_policy
]
class TestBestInetLinkKnobDisabledSDWANEnabledNotUsingINETLink(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Jira ID: VXOA-60388
    CFD automation
    TE-771: BIO hub internet breakout policy drop.
    VXOA-Best Internet Link:
    1. Configure BIO for
        Break out locally as preferred policy order for branch settings with the right label added.
        Configure 3 policies in the order: passthrough(1), backhaul(2), drop(3 - default) in the HUB internet policy. Verify traffic, which should follow the exact order,
    Negetive case: re-order the preferred policy and verify the traffic to exactly adhere to the policy order.
    author:Daneswari
    """
    def init(self):
        self.max_tun = 2
        self.ol_data = {
                "name": self.overlay_name,
                "topology": {
                    "topologyType": 1,
                    "hubs": [self.a_ne],
                    "useRegions": False,
                    "externalHubs": []
                },
                "match": {
                    "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name
                },
                "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                },
                "wanPorts": {
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]])],  # MPLS
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                },
                "bondingPolicy": 3,
                "useBackupOnBrownout": False,
                "pathLoading": 1,
                "minFecPercentage": 0,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 2,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "trafficClass": "1",
                "boostTraffic": False,
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "local_breakout"
                    ],
                    "localBreakout": {
                        "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]])  # INET1
                                    ],
                        "backup": []
                    },
                    "pathLoad": 2,
                    "serviceLevelObjective": 2,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": self.excludeBrownoutLinks
                },
                "hubInternetPolicies": {
                    self.a_ne: {
                        "policyList": [
                            "local_breakout",
                            "backhaul_via_overlay"
                        ],
                        "localBreakout": {
                            "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]])], # INET1
                            "backup": []
                        },
                        "pathLoad": 2,
                        "serviceLevelObjective": 2,
                        "brownoutLossThreshold": 0,
                        "brownoutLatencyThreshold": 0,
                        "brownoutJitterThreshold": 0,
                        "bandwidthThreshold": 80,
                        "excludeBrownoutLinks": self.excludeBrownoutLinks
                    }
                },
                "zoneId": 0
            }

    def send_verify_local_breakout_trfc(self):
        # verify local breakout trfc
        self.step.genStep("verify local breakout trfc on ECVA")
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')), src_sess=self.tga['tgsess'])
        self.step.genStep("Verify flow on ECVA")
        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.rx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.route_lan_routing = "lan0"
        self.route_wan_routing = None #skip verification
        self.tx_reason = "primary"
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.tgb_eth1 = self.tga_eth1 #In library its always checking with self.tgb_eth1 ip so.
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=0)

    def send_verify_backhaul_trfc(self):
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')), src_sess=self.tga['tgsess'])
        self.step.genStep("Verify flow on ECVA")
        self.tx_action = self.tunnel_overlay
        self.rx_action = self.tunnel_overlay
        self.config_tx = self.tunnel_overlay
        self.route_wan_routing = self.tunnel_overlay
        self.route_lan_routing = "lan0"
        self.tgb_eth1 = self.tga_eth1
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=0)

    def send_verify_trfc_policy_drop(self):
        self.step.genStep("check trfc policy drop")
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')), src_sess=self.tga['tgsess'])
        self.step.genStep("Verify on ECVA. Internet policy is blank so traffic should drop with reason dropped due to overlay internet policy")
        # self.tx_action = "Policy drop"
        self.rx_action = None #skip verification
        # self.route_wan_routing = "Policy drop"
        self.route_lan_routing = None #skip verification
        #self.tx_reason = "Dropped due to overlay internet policy"
        #self.config_tx = "pass-through"
        #Values got changed from vxoa-9.2.0.0. Issue: VXOA-62519
        self.tx_reason = "Drop action hit in Preferred Policy Order"
        # self.config_tx = "Policy drop"
        beyond930 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0422')))
        if beyond930:
            self.config_tx = "Policy Drop"
            self.tx_action = "Policy Drop"
            self.route_wan_routing = "Policy Drop"
        else:
            self.config_tx = "Policy drop"
            self.tx_action = "Policy drop"
            self.route_wan_routing = "Policy drop"
        if self.spa_current_version.startswith("9.0") or self.spa_current_version.startswith("9.1"):
            self.tx_reason = "Dropped due to overlay internet policy"
            self.config_tx = "pass-through"
        self.tgb_eth1 = self.tga_eth1 #In library its always checking with self.tgb_eth1 ip so.
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=0)

    def test_best_internet_link_CFD_TE771_tc2_internet_breakout_policy(self):
        self.configOverlay(data=self.ol_data)
        time.sleep(30)
        self.send_verify_local_breakout_trfc()
        #change inet policy order
        self.step.genStep("Reorder internet brakout policy")
        self.ol_data["hubInternetPolicies"][self.a_ne]["policyList"] = [
            "backhaul_via_overlay",
            "local_breakout"
        ]
        self.configOverlay(data=self.ol_data)
        time.sleep(30)
        #add haispin routes
        self.step.genStep("Config hairpin route on ECVB")
        self.nexthop_ip = self.getNexthopIp(spsess=1, interface="wan1")
        cmds = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 dir any") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        self.step.genInfo("Wait 2-3 mins.")
        time.sleep(120)
        self.send_verify_backhaul_trfc()
        #remove route to make sure bakhaul should fail then trfc will choose local breakout.
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))

        self.send_verify_local_breakout_trfc()

        #make INT1 down, then action should be policy drop
        self.step.genStep("Bring INET1(WAN1) down blackout on ECV A")
        self.spsessions[0].execute("interface wan1 shutdown")

        self.send_verify_trfc_policy_drop()


    def restoreAdd(self):
        self.step.genStep(("ECVA interface up and remove 0.0.0.0 in ECVB."))
        self.spsessions[0].execute("no interface wan1 shutdown")
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))

