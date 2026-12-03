import lab_credentials
import pytest
import time
import urllib.request, urllib.error, urllib.parse

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_misc,
    pytest.mark.test_ipsla_VXOA_57325
]
class TestIPSLAVXOA57325(SystemVxoaIPSLARebootTemp,TestCase):
    """
    This testcase is to automate steps from VXOA-57325 and VXOA-51374
    VXOA-57325: IPSLA monitor through tunnel could not be installed if no source interface is present
    VXOA-51374: IPSLA2: if tunnel used by IPSLA monitor deleted, drop flow
    author: rbaranwal
    """

    def test_ipsla_VXOA_57325(self):
        self.overlaysSetupAndApply()
        self.ol_tunnel = 'to_SYSTEST6-VXB_MPLS-MPLS'
        self.configureIPSLA(monitor_type='http-monitor', use_sourceport=False) # add ipsla rule without source port or source port label
        self.step.genInfo('Added IPSLA rule successfully without source interface or source port label for tunnel')
        self.ipsla_state_expected="Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        self.deleteIPSLARule()
        self.upInterface()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addNewLabel()
        self.verifyAddedLables()
        self.enableSubnetSharing()
        self.step.genInfo("Waiting for 120 secs.")
        time.sleep(120)
        self.addLoopbackInterface(label_index=self.source_interface_label_index)
        self.configureRoute()
        self.ipsla_url = lab_credentials.get('ipsla_host')
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        self.ol = genRandomChar("alphabet", 8)
        data = {"name": self.ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                "useBackupOnBrownout": False,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]], "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout"],
                                   "localBreakout": {"primary": []}}}
        self.overlaysSetupAndApply(ol=self.ol, data=data, max_tun=3)
        self.ol_tunnel = 'to_SYSTEST6-VXB_MPLS-MPLS'
        self.configureIPSLA(monitor_type='http-monitor')
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()
        self.checkalarm()
        self.step.genInfo("Waiting for 60 secs.")
        time.sleep(60)
        # nslookup lab_credentials.get('ipsla_host')
        res = self.tgb['tgsess'].execute('nslookup %s' % self.ipsla_url)
        ipslaURL_ip = re.findall(r'Address: (.*)', res)[-1].strip()
        self.step.genInfo("Dest IP identified for flow verification is %s" % ipslaURL_ip)
        self.getFlowsRest(src_ip=self.loopbackip, dst_ip=ipslaURL_ip, protocol='tcp', ended_flow=True)
        assert_true(self.flows[-1][27] == self.ol_tunnel, "Flow doesn't pass with expected tunnel")
        self.shutdownInterface()
        self.ipsla_state_expected = "Down"
        self.checkIPSLAState()
        self.checkalarm(alarm_expected=True)
        # nslookup lab_credentials.get('ipsla_host')
        res = self.tgb['tgsess'].execute('nslookup %s' % self.ipsla_url)
        ipslaURL_ip = re.findall(r'Address: (.*)', res)[-1].strip()
        self.step.genInfo("Dest IP identified for flow verification is %s" % ipslaURL_ip)
        self.getFlowsRest(src_ip=self.loopbackip, dst_ip=ipslaURL_ip, protocol='tcp', ended_flow=True)
        assert_true(self.flows[-1][27].lower() == 'Policy drop'.lower(), "Flow doesn't pass with expected tunnel")
        self.configureRoute(status=False)

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.upInterface()
        self.deleteIPSLARule()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.delNewLabel()