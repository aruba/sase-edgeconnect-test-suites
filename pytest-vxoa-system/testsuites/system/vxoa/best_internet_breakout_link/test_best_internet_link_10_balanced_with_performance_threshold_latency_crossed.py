import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_10_balanced_with_performance_threshold_latency_crossed
]
class TestSelectionBalancedPerformanceThresholdLatencyCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 10:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 2
        self.serviceLevelObjective = 2
        self.brownoutLatencyThreshold = 200
        self.excludeBrownoutLinks = True
        self.decisionCount = "3"
        # self.bkupDisiCount = "0"
        self.inet_link_rank_based = "MOS attribute and loadbalance pathload"
        #self.priList = "2 4 6"
        self.priList = ["wan1", "wan2", "lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_10_balanced_with_performance_threshold_latency_crossed(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def after(self):
        self.decisionCount = "2"
        # self.bkupDisiCount = "0"
        #self.priList = "4 6"
        self.priList = ["wan2", "lan2"]
        self.step.genStep("Add Latency in INTE1 400 ms using tc qdisc commands , wait for 3-4 mins.")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result)
        self.step.genInfo("Wait 3-4mins.")
        time.sleep(200)
        self.sendTraffic()  # Make underlay active
        self.verifyBreakoutLink(self.spsessions[1])

        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        # self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x801):MOS brownout-limit-crossed"
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        self.best_reason = "(0x801):MOS brownout-limit-crossed"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 200ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        self.step.genInfo("Wait 3-4mins.")
        time.sleep(200)


