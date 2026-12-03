import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_7_all_primary_link_crossed_with_latency_hairpin_flow_to_backhaul
]
class TestBestInetLinkTwoPrimaryTwoLatencyHairpinToBackhaul(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link7:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.inet_fallthru_next_policy = "1"
        self.decisionCount = "0"
        self.bkupDisiCount = "0"
        # self.bkupList = "6"
        self.brown_latency = "200"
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
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]]),  # MPLS1
                                str(self.wan_labels[self.drive_data['wan_labels'][1]]),  # INET1
                                str(self.wan_labels[self.drive_data['wan_labels'][2]]),  # INET2
                                str(self.wan_labels[self.drive_data['wan_labels'][3]])],  # INET3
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
                        "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                                    str(self.wan_labels[self.drive_data['wan_labels'][2]])
                                    ],
                        "backup": []
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 5,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 200,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": True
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
                        "pathLoad": 1,
                        "serviceLevelObjective": 5,
                        "brownoutLossThreshold": 0,
                        "brownoutLatencyThreshold": 200,
                        "brownoutJitterThreshold": 0,
                        "bandwidthThreshold": 80,
                        "excludeBrownoutLinks": True
                    }
                },
                "zoneId": 0
            }

    def test_best_internet_link_7_all_primary_link_crossed_with_latency_hairpin_flow_to_backhaul(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.step.genStep("Add Latency in link INTE1 and INTE2 - 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.wanemsessions[2].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result)
        self.step.genInfo(config_result1)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result1)
        self.step.genInfo("Wait 2-3 mins.")
        time.sleep(120)
        self.sendTraffic()
        self.step.genStep("Config hairpin route.")
        self.nexthop_ip = self.getNexthopIp(spsess=0, interface="wan1")
        cmds = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 dir any") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))

    def after(self):
        # Ping <redacted-ip> and check flows - Ping is successful
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))

        self.step.genStep("Verify on ECVA.")
        self.tx_action = self.tunnel_overlay
        self.best_reason = None
        self.route_wan_routing = self.tunnel_overlay
        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=2, index=0, sp_index=0)

        self.tx_action = "Passthrough_INET3_%s" % self.overlay_name
        self.best_reason = "(0x8):manual"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=2, index=1, sp_index=0)

        self.step.genStep("Verify on ECVB.")
        self.tx_action = self.tunnel_overlay2
        # self.best_reason = "(0x5108):manual partial-results no-backup-link fallback-to-next-policy"
        self.best_reason = "(0x5a00):brownout-limit-crossed no-primary-link no-backup-link fallback-to-next-policy"
        self.route_wan_routing = self.tunnel_overlay2
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 200ms")
        self.wanemsessions[2].execute("tc qdisc del dev eth1 root netem delay 200ms")
        time.sleep(120)
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        config_result1 = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result1)
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
