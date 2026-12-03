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
    pytest.mark.test_vrf_loopback_config
]

class TestVrfLoopbackConfig(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56324 : Testcase to check vrf loopback configuration
		 Keywords:VRF,SDWAN,ZONE,Loopback
    author: Nithya Veluswamy

    """

    def test_VrfLoopbackConfig(self):

        self.init2()

        time.sleep(60)

        # -------------------------Verify the LOOPBACKS Created during Setup TC1 & TC5  - Verification

        self.verify_vrf_loopback_interface(self.sps, self.loopback_names, self.vrf_ids, self.ip_addresses)

        self.step.genStep("Verify Recahability - VRF Default  TC7")

        self.verify_Reachability(self.loopback_ip_map['lo12'], self.tgs[0], self.tgs[1], self.spsession,
                                 self.spsession_other, vrf1='Default', vrf2='Default')

        # ---------------------SHUT/NO SHUT of LOOPBACK INTERFACE

        self.step.genStep("Flap Default Loopback interface ")

        self.spsession.execute("interface lo12 shutdown")

        self.spsession.execute("no interface lo12 shutdown")

        time.sleep(30)

        self.verify_Reachability(self.loopback_ip_map['lo12'], self.tgs[0], self.tgs[1], self.spsession,
                                 self.spsession_other, vrf1='Default', vrf2='Default')























































