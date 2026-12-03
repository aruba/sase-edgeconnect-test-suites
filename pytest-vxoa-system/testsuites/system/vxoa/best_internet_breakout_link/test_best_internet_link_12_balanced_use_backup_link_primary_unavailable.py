import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_12_balanced_use_backup_link_primary_unavailable
]
class TestSelectionBalancedUseBackupLinkWhenPrimaryCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 12:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.breakout_pri = [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                             str(self.wan_labels[self.drive_data['wan_labels'][2]])]
        self.breakout_backup = [str(self.wan_labels[self.drive_data['wan_labels'][3]])]
        self.pathLoad = 2
        self.serviceLevelObjective = 2
        self.brownoutLatencyThreshold = 200

        self.decisionCount = "0"
        self.bkupDisiCount = "1"
        #self.bkupList = "6"
        self.bkupList = ["lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_12_balanced_use_backup_link_primary_unavailable(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.step.genStep("Add Latency in INTE1 400 ms using tc qdisc commands , wait for 3-4 mins.")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        self.wanemsessions[2].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result1)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result1)
        self.step.genInfo("Wait 3-4mins.")
        time.sleep(200)

    def after(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x281):MOS loadbalance no-primary-link"
        self.best_reason = "(0xa01):MOS brownout-limit-crossed no-primary-link"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x281):MOS loadbalance no-primary-link"
        self.best_reason = "(0xa01):MOS brownout-limit-crossed no-primary-link"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

        # Ping www.cnn.com from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_2814')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x281):MOS loadbalance no-primary-link"
        self.best_reason = "(0xa01):MOS brownout-limit-crossed no-primary-link"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2814')), count=1, index=0, sp_index=1)

        # Ping <redacted-domain> from tgb
        #self.sendTraffic(dst_ip="<redacted-domain>")
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_2437')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x281):MOS loadbalance no-primary-link"
        self.best_reason = "(0xa01):MOS brownout-limit-crossed no-primary-link"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2437')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 200ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        self.wanemsessions[2].execute("tc qdisc del dev eth1 root netem delay 200ms")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result1)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result1)
        self.step.genInfo("Wait 3-4mins.")
        time.sleep(200)
