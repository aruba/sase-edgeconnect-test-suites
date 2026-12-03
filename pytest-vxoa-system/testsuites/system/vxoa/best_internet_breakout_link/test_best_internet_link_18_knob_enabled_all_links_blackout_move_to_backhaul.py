import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.test_best_internet_link_18_knob_enabled_all_links_blackout_move_to_backhaul
]
class TestBestInetLinkKnobEnabledAllLinksDownUseBackhaul(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link18:
    author:zdai
    """

    def init(self):
        self.decisionCount = "1"
        self.bkupDisiCount = "0"
        self.inet_fallthru_next_policy = "1"
        self.excludeBrownoutLinks = True
        #self.priList = "6"
        self.priList = ["lan2"]
        self.max_tun = 4
        self.brownoutLatencyThreshold = 150
        self.ol_data = self.ol_data_hub

    def before(self):
        self.step.genStep("Bring INET1 and INET2 interface DOWN ( link down).")
        self.spsessions[1].execute("interface wan1 shutdown")
        self.spsessions[1].execute("interface wan2 shutdown")
        # self.step.genInfo("Wait 1-2mins.")
        # time.sleep(90)

        self.step.genStep("Config hairpin route.")
        self.nexthop_ip = self.getNexthopIp(spsess=0, interface="wan1")
        cmds = [("subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 dir any") % self.nexthop_ip,
                ("subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))

    def after(self):
        # It should backhaul traffic to ECVA and use INET3 link for internet traffic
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
        self.best_reason = "(0x5301):MOS tunnel-down no-primary-link no-backup-link fallback-to-next-policy"
        self.route_wan_routing = self.tunnel_overlay2
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

    def systemVxoaBestInternetBreakoutTemp(self):
        # Config overlay
        self.configOverlay(data=self.ol_data_hub)
        self.before()
        self.step.genStep("Time sleep 60s, for stable.")
        time.sleep(60)
        self.verifyBreakoutLink(self.spsessions[0])
        self.after()

    def test_best_internet_link_18_knob_enabled_all_links_blackout_move_to_backhaul(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def restoreAdd(self):
        self.step.genStep(("ECVB interface up and remove 0.0.0.0 in ECVA."))
        self.spsessions[1].execute("no interface wan1 shutdown")
        self.spsessions[1].execute("no interface wan2 shutdown")
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
