import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v2,
    pytest.mark.CFD_TE_1196,
    pytest.mark.test_best_internet_link_CFD_TE1196_session_affinity
]
class TestBestInetLinkCFDTE1196SessionAffinity(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    Jira ID: VXOA-
    CFD automation : Session-Affinity overiding the overlay policy decision and choosing incorrect internet passthru of other overlay.
    TE-1196: Automation of issue VXOA-70647 related to choosing proper internet passthrough.
    author:Daneswari

    Category/group: Best internet break out
    Feature: best internet break out(session affinity)
    CFD: VXOA-70647 and TE-1196
    Supported version: 9.x

    VXOA-Best Internet Link:
    1. Configure 2 BIOs for
        Break out locally as preferred policy order with the right label added.
        Overlay acl match criteria port 80 and other one with port 443.
    2. Verify traffic, which should take corresponding overlay.

    """
    def init(self):
        pass

    def configure_bios(self):
        self.match_port = [80, 443]
        for i in range(2):
            ol = f"overlay_{self.match_port[i]}"
            self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
            data = {"name": ol,
                    "match": {
                        "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"10\":{\"either_port\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (
                            ol, self.match_port[i])},
                    "useBackupOnBrownout": False,
                    "wanPorts": {"primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]])],  # MPLS
                                 "secondary": [],
                                 "backup": [],
                                 "multiCrossConnect": {}
                                 },
                    "internetPolicy": {"policyList": ["local_breakout"],
                                       "localBreakout": {
                                           "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]]),  # INET1
                                                       str(self.wan_labels[self.drive_data['wan_labels'][2]])], "backup": []},
                                       }}
            self.ol_id = self.gmsrest.addOverlay(data)
            self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 180 secs.")
        time.sleep(180)

    def test_best_internet_link_CFD_TE1196_session_affinity(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.configure_bios()
        port = 443
        self.overlay_name = f"overlay_{port}"
        # self.step.genStep("Verify on ECVA. Internet policy is 'Use branch settings' so internet traffic should breakout locally")
        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.rx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.best_reason = "(0x20):in-house-metric"
        self.tgb_eth1 = self.tga_eth1  # In library its always checking with self.tgb_eth1 ip so.
        self.port = str(port)
        #self.tga['tgsess'].execute(f"curl -I -k https://<redacted-ip>:{port} &")
        self.tga['tgsess'].execute("killall -9 wget")
        self.tga['tgsess'].execute(f"wget https://<redacted-ip>:80 &")
        self.tga['tgsess'].execute(f"wget https://<redacted-ip>:443 &")
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=0)
        self.tga['tgsess'].execute("killall -9 wget")

