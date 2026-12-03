import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.configurationcli import *
from conftest import assert_true

pytestmark = [
    pytest.mark.system_test_vxoa_interface_as_tunnel_source,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_mini,
    pytest.mark.system_test_vxoa_interface_as_tunnel_source_dhcpv4_slaac,
    pytest.mark.test_zzz_interface_as_a_tunnel_source_dhcpv4_slaac_teardown
]
class test_zzz_interface_as_a_tunnel_source_dhcpv4_slaac_teardown(InterfaceAsTunnelSourceTemp, TestCase):
    """
    Teardown File for dhcpv4_slaac testcases under ESW-921: Interface as Tunnel Source and DORA Process Restart

    Supported Version: <redacted-ip>+
    Category/group: Tunnel
    Feature: Interface as Tunnel Source and DORA Process Restart
    author: nikhitha

    steps:
    1. Remove dhcpd and radvd service on wanem
    2. Disable Restart DHCP
    3. Remove Business Intent Overlay
    4. Restore original Deployment on both appliances

    """
    def init(self):
        self.src_tg = 'TGA1'
        self.dst_tg = 'TGB1'
        self.tgs_name = [self.src_tg, self.dst_tg]

    def test_zzz_interface_as_a_tunnel_source_dhcpv4_slaac_teardown(self):

        self.removeWanemDhcpdServices(intf_mode = 'dhcpv4_slaac')

        self.step.genStep("Disable Restart DHCP on Appliance A")
        self.enableDisableRestartDhcp(sp=self.sps[0], enable=False)

        self.removeBIO()

        self.restoreDeployment(self.sps[0])
        self.restoreDeployment(self.sps[1])


    def tearDown(self):
        try:
            time.sleep(30)
            self.step.genInfo("Teardown")
            self.step.genInfo("Closing the SP sessions")
            self.ecva.close()
            self.step.genStep('Close wanem session.')
            closeWanemCliSession(self.wanem_sess)
            self.step.genStep("Clear all TG Infos")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)