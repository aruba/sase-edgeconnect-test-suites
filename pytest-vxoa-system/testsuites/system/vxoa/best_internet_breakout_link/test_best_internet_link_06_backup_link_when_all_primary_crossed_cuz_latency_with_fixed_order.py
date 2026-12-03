import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_6_backup_link_when_all_primary_crossed_cuz_latency_with_fixed_order
]
class TestBestINETLinkAllPrimaryCrossedCuzLatencyFixedOrder(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 6:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.inet_fallthru_next_policy = "1"
        self.decisionCount = "0"
        self.bkupDisiCount = "1"
        #self.bkupList = "6"
        self.bkupList = ["lan2"]
        self.brown_latency = "200"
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
                                ],
                    "backup": [str(self.wan_labels[self.drive_data['wan_labels'][3]])]
                },
                "pathLoad": 1,
                "serviceLevelObjective": 5,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 200,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": True
            },
            "zoneId": 0
        }

    def test_best_internet_link_6_backup_link_when_all_primary_crossed_cuz_latency_with_fixed_order(self):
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
        self.step.genInfo("Wait 3-4 mins.")
        time.sleep(180)
        self.sendTraffic()

    def after(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x908):manual partial-results"
        self.best_reason = "(0xa08):manual brownout-limit-crossed no-primary-link"
        # (0x8):manual 7.Check Best internet link choice reason in flows-Maual-Partial(asking developmet to change it)
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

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
