import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_5_fixed_order_when_performance_threshold_crossed
]
class TestBestINETLinkFixedOrderWhenPerformanceCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 5:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.decisionCount = "2"
        #self.priList = "4 6"
        self.priList = ["wan2", "lan2"]
        self.route_lan_routing = "lan0"
        self.ol_data = {
            "name": self.overlay_name,
            "topology": {
                "topologyType": 1,
                "hubs": [],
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
                    "local_breakout"  # , "backhaul_via_overlay"
                ],
                "localBreakout": {
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                                str(self.wan_labels[self.drive_data['wan_labels'][2]]),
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
                "excludeBrownoutLinks": False
            },
            "zoneId": 0
        }

    def test_best_internet_link_5_fixed_order_when_performance_threshold_crossed(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.step.genStep("Add Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result)
        self.step.genInfo("Wait 3-4mins.")
        time.sleep(90)
        self.sendTraffic()
        time.sleep(90)

    def after(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        # self.best_reason = "(0x8):manual"
        self.best_reason = "(0x808):manual brownout-limit-crossed"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
