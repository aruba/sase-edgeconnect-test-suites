import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.test_best_internet_link_13_knob_disabled_all_primary_brownout_move_to_backup
]
class TestBestInetLinkKnobDisabledPrimayDownMoveToBackup(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link13:
    author:zdai
    """

    def init(self):
        self.decisionCount = "0"
        self.bkupDisiCount = "1"
        self.inet_fallthru_next_policy = "0"
        #self.bkupList = "4"
        self.bkupList = ["wan2"]
        self.brownoutLatencyThreshold = 150
        # self.brown_latency = "200"
        self.ol_data = self.ol_data_hub
        self.max_tun = 4

    def test_best_internet_link_13_knob_disabled_all_primary_brownout_move_to_backup(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.step.genStep("Add Latency in link INTE1 - 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result)
        self.step.genInfo("Wait 1-2mins.")
        time.sleep(90)

    def after(self):
        # Ping <redacted-ip> and check flows - Ping is successful
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))

        self.step.genStep("Verify on ECVB.")
        self.tx_action = "Passthrough_INET2_%s" % self.overlay_name
        self.best_reason = "(0xa01):MOS brownout-limit-crossed no-primary-link"
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 200ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        # cmds = ["no subnet 0.0.0.0/0 nexthop %s interface wan1" % self.nexthop_ip]
        # map(lambda x: self.spsessions[0].execute(x), cmds)