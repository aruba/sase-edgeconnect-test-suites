import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_interface,
    pytest.mark.test_ipsla_interface_mpls_disabletunnel_interval_1
]
class TestIpslaInterfaceMPLSDisableTunnelInterval1(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28168: IP SLA - Interface monitor - set monitor type=interface;select-interface=mpls;interval=1 sec;down-action=disable tunnel & up-action=enable tunnel
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.up_action = self.drive_data['up_action'][2]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.monitor_label = self.drive_data['monitor_label'][1]
        self.dn_action = self.drive_data['dn_action'][0]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][0]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][0]

    def before(self):
        self.createPassthroughTunnel()

    def after(self):
        self.deletePassthroughTunnel()

    def checkDownResults(self):
        sess = self.spsessions[2]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Down - IP SLA Disabled")
        count1 = response.count("Up - IP SLA Disabled")
        if count == 1 or count1 == 1:
            self.step.genInfo("IP SLA disable the tunnel.")
        else:
            assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        sess = self.spsessions[2]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable tunnel failed.')

    def test_IpslaInterfaceMPLSDisableTunnelIInterval1(self):
        self.systemVxoaIPSLATemp()
