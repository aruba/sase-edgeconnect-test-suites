import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.test_best_internet_link_17_knob_enabled_all_links_brownout_move_to_backhaul
]
class TestBestInetLinkKnobDisabledAllLinksDownUsePrimary(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link17:
    author:zdai
    """

    def init(self):
        self.excludeBrownoutLinks = True
        self.decisionCount = "0"
        self.bkupDisiCount = "0"
        self.inet_fallthru_next_policy = "1"
        self.brown_latency = "150"
        self.brownoutLatencyThreshold = 150
        self.ol_data = self.ol_data_hub
        self.max_tun = 4

    def test_best_internet_link_17_knob_enabled_all_links_brownout_move_to_backhaul(self):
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

        self.step.genStep("Add Latency in link INTE1 and INTE2 - 400 ms using tc qdisc commands")
        self.wanemsessions[1].execute("tc qdisc add dev eth1 root netem delay 400ms")
        self.wanemsessions[2].execute("tc qdisc add dev eth1 root netem delay 400ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result1)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 1000 delay 400ms" in config_result1)

        self.step.genStep("Config hairpin route.")
        self.nexthop_ip = self.getNexthopIp(spsess=0, interface="wan1")
        cmds = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 dir any") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))

        self.step.genInfo("Wait 1-2mins.")
        time.sleep(90)

    def after(self):
        self.abortSendTraffics()
        #  It should backhaul traffic to ECVA and use INET3 link for internet traffic
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))

        self.step.genStep("Verify on ECVA.")
        self.tx_action = self.tunnel_overlay
        self.best_reason = None
        self.route_wan_routing = self.tunnel_overlay
        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=2, index=0, sp_index=0)

        self.tx_action = "Passthrough_INET3_%s" % self.overlay_name
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=2, index=1, sp_index=0)

        self.step.genStep("Verify on ECVB. If all primary/backup links are blacked out, only then move to next policy.")
        self.tx_action = self.tunnel_overlay2
        self.best_reason = "(0x5a00):brownout-limit-crossed no-primary-link no-backup-link fallback-to-next-policy"
        self.route_wan_routing = self.tunnel_overlay2
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)
        """
        self.sendTraffic(dst_ip="<redacted-ip>")
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.best_reason = "(0x1a00):brownout-limit-crossed no-primary-link no-backup-link"
        self.verifyFlowDetail("<redacted-ip>", count=1, index=0, sp_index=1)
        """

    def restoreAdd(self):
        self.step.genStep("Restore inbound bw and outbound bw.")
        cmds = ["system router rtr2 ip %s inbound-max-bw 0" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr2 ip %s outbound-max-bw 4000" % self.tb_para['ecvb-wan0-ip'],
                "system router rtr3 dhcp vlan 0 inbound-max-bw 0", "system router rtr3 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 0", "system router rtr4 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr5 dhcp vlan 0 inbound-max-bw 0", "system router rtr5 dhcp vlan 0 outbound-max-bw 4000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        self.step.genStep("Remove Latency in INTE1 400 ms using tc qdisc commands.")
        self.wanemsessions[1].execute("tc qdisc del dev eth1 root netem delay 200ms")
        self.wanemsessions[2].execute("tc qdisc del dev eth1 root netem delay 200ms")
        config_result = self.wanemsessions[1].execute("tc qdisc show")
        config_result1 = self.wanemsessions[2].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result)
        assert_true("dev eth1 root refcnt 2 limit 10240p" in config_result1)

        self.step.genStep(("ECVB interface up and remove 0.0.0.0 in ECVA."))
        self.spsessions[1].execute("no interface wan1 shutdown")
        self.spsessions[1].execute("no interface wan2 shutdown")
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))