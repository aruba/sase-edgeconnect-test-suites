import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.CFD_TE_762,
    pytest.mark.test_best_internet_link_14_knob_disabled_all_links_brownout_use_local_primary_cfd_175_200ms
]
class TestBestInetLinkKnobDisabledAllLinksDownUsePrimary(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Jira ID: VXOA-60381
    CFD automation
    TE-762: Threshold latency 175ms and introduced latency 200ms.
    best interet reason : (0x1a00):brownout-limit-crossed no-primary-link no-backup-link
    author:Daneswari
    """

    def init(self):
        self.decisionCount = "0"
        self.bkupDisiCount = "0"
        self.inet_fallthru_next_policy = "0"
        self.brown_latency = "175"
        self.brownoutLatencyThreshold = 175
        self.ol_data = self.ol_data_hub
        self.max_tun = 4

        self.latency = "200"

    def test_best_internet_link_14_knob_disabled_all_links_brownout_use_local_primary_cfd_175_200ms(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.step.genStep("Config inbound bw 50000 and outbound bw 50000.")
        cmds = ["system router rtr2 ip %s inbound-max-bw 50000" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr2 ip %s outbound-max-bw 50000" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr3 dhcp vlan 0 inbound-max-bw 50000",
                "system router rtr3 dhcp vlan 0 outbound-max-bw 50000",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 50000",
                "system router rtr4 dhcp vlan 0 outbound-max-bw 50000",
                "system router rtr5 dhcp vlan 0 inbound-max-bw 50000",
                "system router rtr5 dhcp vlan 0 outbound-max-bw 50000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))

        self.step.genStep("Add Latency in link INTE1 and INTE2 - 1 ms using tc qdisc commands")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay "+self.latency+"ms")
        self.wanemsessions[2].execute("tc qdisc add dev eth1 root netem delay "+self.latency+"ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result1)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay "+self.latency+"ms" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay "+self.latency+"ms" in config_result1)
        self.step.genInfo("Wait 1-2mins.")
        time.sleep(120)

    def after(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.best_reason = "(0x1a00):brownout-limit-crossed no-primary-link no-backup-link"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        self.step.genStep("Restore inbound bw and outbound bw.")
        cmds = ["system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr2 ip %s outbound-max-bw 4000" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr3 dhcp vlan 0 inbound-max-bw 0", "system router rtr3 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 0", "system router rtr4 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr5 dhcp vlan 0 inbound-max-bw 0", "system router rtr5 dhcp vlan 0 outbound-max-bw 4000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        self.step.genStep("Remove Latency in INTE1 1 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay "+self.latency+"ms")
        self.wanemsessions[2].execute("tc qdisc del dev eth1 root netem delay "+self.latency+"ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result1)