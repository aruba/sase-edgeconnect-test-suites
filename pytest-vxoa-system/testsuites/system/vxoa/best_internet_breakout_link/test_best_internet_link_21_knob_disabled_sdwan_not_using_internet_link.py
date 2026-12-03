import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.test_best_internet_link_21_knob_disabled_sdwan_not_using_internet_link
]
class TestBestInetLinkKnobDisabledSDWANEnabledNotUsingINETLink(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link21:
    author:zdai
    """

    def init(self):
        self.decisionCount = "1"
        self.bkupDisiCount = "0"
        self.inet_fallthru_next_policy = "0"
        # self.excludeBrownoutLinks = True
        #self.priList = "2"
        self.priList = ["wan1"]
        # self.bkupList = "4"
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
                        "local_breakout", "backhaul_via_overlay"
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
                            "local_breakout"
                        ],
                        "localBreakout": {
                            "primary": [
                                str(self.wan_labels[self.drive_data['wan_labels'][3]])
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
                    }
                },
                "zoneId": 0
            }

    def before(self):
        self.step.genStep("Config hairpin route.")
        self.nexthop_ip = self.getNexthopIp(spsess=0, interface="wan1")
        cmds = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 dir any") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
        self.step.genInfo("Wait 2-3 mins.")
        time.sleep(120)
        self.sendTraffic()

    def after(self):
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.step.genStep("Verify on ECVB. It takes Primary link INTE1 when there are no samples.")
        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        self.step.genStep("Bring INET1(WAN1) down blackout.")
        self.spsessions[1].execute("interface wan1 shutdown")
        self.sendTraffic()  # Keep overlay active
        time.sleep(10)

        # After INTE1 black-out /DOWN , It is back-hauling traffic to ECVA
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))

        self.step.genStep("Verify on ECVB. If all primary/backup links are blacked out, only then move to next policy.")
        self.tx_action = self.tunnel_overlay2
        self.best_reason = "(0x5381):MOS tunnel-down no-primary-link no-backup-link fallback-to-next-policy all-links-blackout"
        self.route_wan_routing = self.tunnel_overlay2
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def test_best_internet_link_21_knob_disabled_sdwan_not_using_internet_link(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def restoreAdd(self):
        self.step.genStep(("ECVB interface up and remove 0.0.0.0 in ECVA."))
        self.spsessions[1].execute("no interface wan1 shutdown")
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
