import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_ping_label_nointerface_neg
]
class TestIpslaPingLabelNointerfaceNeg(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This testcase is to automate steps from TE-747, VXOA-57500, VXOA-56056, VXOA-57113
    and VXOA-45199, VXOA-55673, VXOA-57435
    TE-747: Automation for IPSLA reboot test case
    VXOA-57500: Deleting a ping based IPSLA monitor could end up uninstalling a wrong rule
    VXOA-56056: IP SLA remains down with Overlay, Underlay chosen
    VXOA-57113: HTTP IP SLA Probes going via Wrong Tunnel
    VXOA-45199: Trim leading and trailing white spaces from IPSLA monitor destination strings
    VXOA-55673: IP SLA: With more than1 target in a single IPSLA rule,
                IP SLA status is down when few of the rules are still in INIT
    VXOA-57435: IPSLA: Ping monitor moves to UP soon after 1 successful ping without waiting for UP threshold




    author: rbaranwal
    """

    def init(self):
        self.test_ipsla_manager = 'MGR_ip-monitor_19'
        self.test_opr_monitor = "OPR_ip-monitor_20"

    def test_ipsla_ping_label_nointerface_neg(self):
        self.addNewLabel()
        self.verifyAddedLables()
        self.overlaysSetupAndApply()
        # VXOA-56056 IP SLA remains down with Overlay, Underlay chosen
        self.ol_tunnel = self.getTunnelInfo(self.spsession)['name'].split('(')[0]
        self.configureIPSLA(monitor_type='ip-monitor',use_srclabel=True)
        self.step.genInfo("Wait for 30 secs.")
        time.sleep(30)
        self.checkalarm(alarm_expected=True)
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.getFlowsRest(src_ip=self.loopbackip, dst_ip=self.remote_ip, protocol='icmp')
        # VXOA-57113 HTTP IP SLA Probes going via Wrong Tunnel
        assert_true(self.ol_tunnel == self.flows[0][27], "IPSLA probes not going via expected tunnel")
        self.checkalarm()
        self.deleteIPSLARule()

        # VXOA-57435 IPSLA: Ping monitor moves to UP soon after 1 successful ping without waiting for UP threshold
        self.ipsla_manager = self.ip_ipsla_manager
        self.configIPSLAForPing(remote_ip=(lab_credentials.get('ip_1296')), interval='1',
                                updown_thresh=["100", "150"], samp_window="300")
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.upInterface()
        for i in range(30):
            status = self.getIPTrackingDebugStatus()
            if status[(lab_credentials.get('ip_1296'))]['Ping State'] == 'HOLDDOWN' and status[(lab_credentials.get('ip_1296'))]['Final State'] == 'DOWN':
                break
            self.step.genInfo("Going to sleep for 20 secs")
            time.sleep(20)
        else:
            assert_true(False, "Error: Actual Ping state: %s\nActual Final State: %s"
                        % (status[(lab_credentials.get('ip_1296'))]['Ping State'], status[(lab_credentials.get('ip_1296'))]['Final State']))
        self.deleteIPSLARule()

        # VXOA-45199 Trim leading and trailing white spaces from IPSLA monitor destination strings
        # VXOA - 55673 IPSLA: With more than1 target in a single IPSLA rule, IPSLA status is down when few of the rules are still in INIT
        self.ipsla_manager = self.ip_ipsla_manager
        self.configIPSLAForPing(remote_ip=(lab_credentials.get('ip_1296') + ' , ' + lab_credentials.get('ip_1297') + ' '), interval='1',
                                updown_thresh=["100", "150"], samp_window="300")
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        for i in range(45):
            ipsla_debug_state = self.getIPTrackingDebugStatus()
            if ipsla_debug_state[(lab_credentials.get('ip_1296'))]['Final State'] == 'UP' and ipsla_debug_state[(lab_credentials.get('ip_1297'))]['Final State'] == 'INIT':
                break
            self.step.genInfo("wait for 10 secs.")
            time.sleep(10)
        else:
            assert_true(ipsla_debug_state[(lab_credentials.get('ip_1296'))]['Final State'] == 'UP'
                        and ipsla_debug_state[(lab_credentials.get('ip_1297'))]['Final State'] == 'INIT',
                        "Error: With leading and trailing spaces in the destination URLs \n"
                        "Actual ipsla_debug_state['<redacted-ip>']['Final State'] is %s \n"
                        ("Actual ipsla_debug_state['" + lab_credentials.get('ip_1297') + "']['Final State'] is %s")
                        % (ipsla_debug_state[(lab_credentials.get('ip_1296'))]['Final State'], ipsla_debug_state[(lab_credentials.get('ip_1297'))]['Final State']))
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()

        for i in range(10):
            ipsla_debug_state = self.getIPTrackingDebugStatus()
            if ipsla_debug_state[(lab_credentials.get('ip_1296'))]['Final State'] == 'UP' and ipsla_debug_state[(lab_credentials.get('ip_1297'))]['Final State'] == 'DOWN':
                break
            self.step.genInfo("Wait for 60 secs.")
            time.sleep(60)
        else:
            assert_true(False, ("Error: Actual " + lab_credentials.get('ip_1296') + " Final State: %s\nActual " + lab_credentials.get('ip_1297') + " Final State: %s")
                        % (ipsla_debug_state[(lab_credentials.get('ip_1296'))]['Final State'],
                           ipsla_debug_state[(lab_credentials.get('ip_1297'))]['Final State']))
        ##
        # VXOA-57500 Deleting a ping based IPSLA monitor could end up uninstalling a wrong rule
        # Add 2 Ping rules with same target, tunnel and source interface with different up/down threshold value.
        # Delete IPSLA rule and verify correct rule is deleted.
        ipsladata = {
            self.ip_ipsla_manager: {
                "operation": {
                    self.ip_opr_monitor: {
                        "type": "ip-monitor",
                        "ip-monitor-ip": self.remote_ip,
                        "ka": "1",
                        "sample-int": "30",
                        "up-thresh": "2",
                        "dn-thresh": "3",
                        "loss-up-thresh": 0,
                        "loss-dn-thresh": 0,
                        "rtt-up-thresh": 0,
                        "rtt-dn-thresh": 0,
                        "tunnel-name": self.ol_tunnel,
                        "src-port-label": self.source_interface_label,
                        "metric-combination": "metric-or"
                    }
                },
                "upAction": "def-alarm",
                "downAction": "alarm",
                "enable": True,
                "comment": "",
                "interval": "30",
                "gms_marked": False
            },
            self.test_ipsla_manager: {
                "operation": {
                    self.test_opr_monitor: {
                        "type": "ip-monitor",
                        "ip-monitor-ip": self.remote_ip,
                        "ka": "1",
                        "sample-int": "30",
                        "up-thresh": "10",
                        "dn-thresh": "20",
                        "loss-up-thresh": 0,
                        "loss-dn-thresh": 0,
                        "rtt-up-thresh": 0,
                        "rtt-dn-thresh": 0,
                        "tunnel-name": self.ol_tunnel,
                        "src-port-label": self.source_interface_label,
                        "metric-combination": "metric-or"
                    }
                },
                "upAction": "def-alarm",
                "downAction": "alarm",
                "enable": True,
                "comment": "",
                "interval": "30",
                "gms_marked": False
            }
        }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.deleteIPSLARule()
        self.ipsla_state_expected = "Up"
        self.ipsla_manager = self.test_ipsla_manager
        self.checkIPSLAState()
        self.checkalarm()
        # Add both the IPSLA rule and verify verifying deleting the second rule
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.ipsla_manager = self.test_ipsla_manager
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.deleteIPSLARule(manager=self.test_ipsla_manager)
        self.ipsla_state_expected = "Up"
        self.ipsla_manager = self.ip_ipsla_manager
        self.checkIPSLAState()
        self.checkalarm()
        # VXOA-45103 - IPSLA monitor does not ping second destination if it is a URL
        self.configureRoute()
        self.ipsla_manager = self.ip_ipsla_manager
        self.configIPSLAForPing(remote_ip=(lab_credentials.get('ip_0383') + ', google.com'), interface="mgmt0", source="interface")
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        ipsla_debug_state = self.getIPTrackingDebugStatus()
        for ip in ipsla_debug_state:
            if ipsla_debug_state[ip]['URL'] == 'google.com':
                remote_ip = ip
        assert_true(ipsla_debug_state[(lab_credentials.get('ip_0383'))]['Final State'] == 'UP')
        assert_true(ipsla_debug_state[remote_ip]['Final State'] == 'UP')
        self.configureRoute(status=False)

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.deleteIPSLARule()
        self.remove_loopback(sps=[self.sp])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()