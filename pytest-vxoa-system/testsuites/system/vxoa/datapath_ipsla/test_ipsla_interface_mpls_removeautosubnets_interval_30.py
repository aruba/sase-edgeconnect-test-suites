import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_interface,
    pytest.mark.test_ipsla_interface_mpls_removeautosubnets_interval_30
]
class TestIpslaInterfaceMPLSRemoveautosubnetsInterval30(SystemVxoaIPSLATemp,TestCase):
    """
    VXOA-28083: IP SLA - Interface monitor - set monitor type=interface;select-interface=MPLS;interval=30 sec; down-action=remove auto subnets & up-action=default subnet action
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.attributes_type = self.drive_data['attributes_type'][0]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.monitor_label = self.drive_data['monitor_label'][1]
        self.dn_action = self.drive_data['dn_action'][0]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][0]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][0]

    def checkDownResults(self):
        response = self.spsessions[2].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.spb_wan0_ip[:-2] + '0/24'
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("IP SLA rule doesn't work")
            else:
                self.step.genStep("The specified IP %s has been deleted from subnet list" % spa_prefix_len)
                break

    def checkUpResults(self):
        response = self.spsessions[2].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spa_prefix_len = self.spb_wan0_ip[:-2] + '0/24'
        for i in range(lines_count):
            if spa_prefix_len in lines[i].strip():
                self.step.genStep("The specified IP %s has been restored to subnet list" % spa_prefix_len)
                return
        assert_true(False, "Restore subnet failed")

    def test_IpslaInterfaceMPLSRemoveautosubnetsInterval30(self):
        self.systemVxoaIPSLATemp()
