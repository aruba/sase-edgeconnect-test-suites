import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_pppoe_temp import SystemVxoaPppoeTemp
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_z_01_verify_pppoe_config_on_cli
]
class testZ01VerifyPppoeConfigOnCli(SystemVxoaPppoeTemp, TestCase):

    """
    VXOA-xxxxx     TE-874 Automation coverage for PPPoE missing corner cases.
                   create pppoe interface through cli and verify functionality.
    author: Pavan JH

    Category/group:     systemtest_vxoa_pppoe,networking_pppoe_mini,test_z_01_verify_pppoe_config_on_cli
    Feature:            PPPoE
    CFD/IFD:                VXOA-39960 and TE-874
    Supported version:  NA

    Testcases:
    1.Create pppoe interface through cli and verify functionality.
    2.cli command 'interface ppp0 shutdown' should not be allowed on PPPoE interfaces

    Steps:
    1. Configure PPPoE on wan0 interfaces of appliance ecv-B
    2. Configure PPPoE server on cisco VRs [rtrB1] device and PPPoE client on SP wan0  interface
    3. Check if the both wan0-ppp0 PPPoE interface are  up and Session is established
    4. Verify PPP interface status to be UP and has acquired IP on the ECVb appliance
    5. Try to Shut down the PPP interface and it should not allow shutdown of ppp interface
    6. Verify appropriate error msg should is shown

    """

    def test_Z01VerifyPppoeConfigOnCli(self):
        self.get_deployment_data()
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        self.step.genStep("Verify PPP functionality on the appliance via CLI ")
        self.config_pppoe_via_cli()
        self.update_deployment_with_pppoe()
        self.verifyPPPoE_virtual()
        self.verifyPPPoE_interface()
        self.step.genStep(" Verify shut down of pppoe interface is not allowed")
        self.pppoe_int_shutdown()

    def tearDown(self):
        try:
            self.uncofig_VR()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            self.step.genStep("Remove PPPoE interface %s" % self.pppoe_name)
            self.config_pppoe_via_cli(config=False)
            time.sleep(10)
            self.restore_deployment()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
