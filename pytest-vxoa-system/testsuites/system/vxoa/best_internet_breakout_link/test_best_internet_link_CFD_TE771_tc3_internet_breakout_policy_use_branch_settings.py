import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.CFD_TE_771,
    pytest.mark.test_best_internet_link_CFD_TE771_tc3_internet_breakout_policy_use_branch_settings
]
class TestBestInetLinkKnobDisabledSDWANEnabledNotUsingINETLink(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Jira ID: VXOA-60389
    CFD automation
    TE-771: BIO hub internet breakout policy drop.
    VXOA-Best Internet Link:
    1. Configure BIO for
        Break out locally as preferred policy order for branch settings with the right label added.
        In HUB Internet Policy, select 'Use Branch settings'
    2. Verify traffic, which should take the branch policy.
    author:Daneswari
    """
    def init(self):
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
                        "local_breakout"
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
                "zoneId": 0
            }

    def test_best_internet_link_CFD_TE771_tc3_internet_breakout_policy_use_branch_settings(self):
        self.configOverlay(data=self.ol_data)
        time.sleep(30)
        self.abortSendTraffics()
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')), src_sess=self.tga['tgsess'])
        self.step.genStep("Verify on ECVA. Internet policy is 'Use branch settings' so internet traffic should breakout locally")
        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.rx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.route_lan_routing = "lan0"
        self.tx_reason = "primary"
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.tgb_eth1 = self.tga_eth1 #In library its always checking with self.tgb_eth1 ip so.
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=0)
