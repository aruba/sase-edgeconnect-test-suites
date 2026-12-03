import pytest
import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_http_label_nointerface_neg
]
class TestIpslaHttpLabelNointerfaceNeg(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This testcase is to automate steps from TE-747, VXOA-57215, VXOA-57172, VXOA-57418, VXOA-57064, VXOA-57112,
    VXOA-56056, VXOA-43669
    TE-747: Automation for IPSLA reboot test case
    VXOA-57125: iptrackd should register to get notified for if_change event
    VXOA-57172: IP SLA alarm "An IP SLA monitor is not installed" is not getting cleared,
                after the IP SLA rules get installed (applicable for Zscaler and Manual IP SLA)
    VXOA-57418: IP SLA: Incorrect IP SLA status is displayed for manually created IP SLA rules,
                when the corresponding tunnels dont exist anymore.
    VXOA-57064: IP SLA: discrepancy observed in UI and CLI retrieval, UI display information is incorrect
    VXOA-57112: Source Port label is not getting passed correctly.
    VXOA-56056: IP SLA remains down with Overlay, Underlay chosen
    VXOA-43669: HTTP IPSLA rule, when we add more than 3 URL, entry goes away from ip-tracking ipsla-http debug
    author: rbaranwal
    """

    def test_ipsla_http_label_nointerface_neg(self):
        self.addNewLabel()
        self.verifyAddedLables()
        self.overlaysSetupAndApply()
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.configureIPSLA(monitor_type='http-monitor', use_srclabel=True)
        self.step.genInfo("Waiting for 30secs")
        time.sleep(30)
        self.checkalarm(alarm_expected=True)
        self.step.genInfo("Verifying VXOA-57215 iptrackd should register to get notified for if_change event")
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        self.ipsla_state_expected="Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.step.genInfo("Verified VXOA-57215")
        self.step.genInfo("Verified VXOA-57172: IP SLA alarm 'An IP SLA monitor is not installed' is not getting cleared")
        self.step.genInfo("VXOA-57418 IP SLA: Incorrect IP SLA status is displayed for manually created IP SLA rules, when the corresponding tunnels dont exist anymore.")
        self.step.genInfo("Verified VXOA-57112: Source Port label is not getting passed correctly.")
        self.gmsrest.removeApplyOverlay()
        self.ipsla_state_expected = "Pending 1st Poll"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.step.genInfo("Verification completed for VXOA-57418")
        # Reapply overlay
        self.overlaysSetupAndApply()
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.configureIPSLA(monitor_type='http-monitor', use_srclabel=True)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.step.genInfo("Verified VXOA-56056: IP SLA remains down with Overlay, Underlay chosen")
        self.step.genInfo("Verifying VXOA-43669: HTTP IPSLA rule, when we add more than 3 URL, entry goes away from ip-tracking ipsla-http debug")
        self.deleteIPSLARule()
        self.configureRoute()
        urls = ['google.com', lab_credentials.get('ipsla_host'), 'yahoo.com', 'cnn.com']
        self.configIPSLAForHttp(url=','.join(urls), interface="mgmt0")
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.step.genInfo("Waiting for 240 secs.")
        time.sleep(240)
        status = self.getHTTPTrackingDebugStatus()
        # Verify for each url present in status as key and their status.
        status_urls = list(status.keys())
        for url in urls:
            for key in status_urls:
                if url in key:
                    break
            else:
                assert_true(False, "Url %s not present in CLI output" % url)
        assert_true(status[lab_credentials.get('ipsla_host')]['Final State'] == 'UP')
        assert_true(status['google.com']['Final State'] == 'DOWN')
        assert_true(status['yahoo.com']['Final State'] == 'DOWN')
        assert_true(status['cnn.com']['Final State'] == 'DOWN')
        self.step.genInfo("Verified VXOA-43669: HTTP IPSLA rule, when we add more than 3 URL, entry goes away from ip-tracking ipsla-http debug")
        self.configureRoute(status = False)

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.deleteIPSLARule()
        self.remove_loopback(sps=[self.sp])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()