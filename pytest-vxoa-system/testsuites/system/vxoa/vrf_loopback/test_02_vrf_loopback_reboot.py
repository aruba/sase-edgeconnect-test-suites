import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_equal
from templates.vxoa.system_vxoa_vrf_loopback import *

pytestmark = [
    pytest.mark.vrf_loopback,
    pytest.mark.test_vrf_loopback_reboot
]

class TestVrfLoopbackReboot(SystemVxoaVRFLoopback,TestCase):

    """
    VXOA:56325: Testcase to check vrf loopback configuration after reboot\
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackReboot(self):

        self.init2()

        # -------------------------REBOOT appliance TC2 - Action

        self.reboot_appliance(self.sps)

        # ------------------------Verify the LOOPBACKS Created during Setup TC2 - Verification

        self.spsession = ApplianceSession(self.sps)

        self.verify_vrf_loopback_interface(self.sps,self.loopback_names, self.vrf_ids, self.ip_addresses)

        self.verify_Reachability(self.loopback_ip_map['lo12'], self.tgs[0], self.tgs[1], self.spsession,
                                 self.spsession_other, vrf1='Default', vrf2='Default')













































































































