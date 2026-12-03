import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_pppoe_temp import SystemVxoaPppoeTemp
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_z_02_verify_max_supported_pppoe_interfaces
]
class testZ02VerifyMaxSupportedPppoeInterfaces(SystemVxoaPppoeTemp, TestCase):

    """
    VXOA-xxxxx     TE-874 Automation coverage for PPPoE missing corner cases.
                   create pppoe interface through cli and verify functionality.
    author: Pavan JH

    Category/group:     systemtest_vxoa_pppoe,networking_pppoe_mini,test_z_02_verify_max_supported_pppoe_interfaces
    Feature:            PPPoE
    CFD:                VXOA-XXXXX and TE-874
    Supported version:  NA

    Testcases:
    1.verify numbers of Supported interfaces via cli and web UI. (supported interfaces ppp0 to ppp9)

    Steps:
    1. Configure PPPoE on wan0 interfaces of appliance ecv-B
    2. Configure PPPoE server on cisco VRs [rtrB1] device and PPPoE client on SP wan0  interface
    3. Check if the both wan0-ppp0 PPPoE interface are  up and Session is established
    4. Verify PPP interface status to be UP and has acquired IP on the ECVb appliance
    5. Repeat the above 4 steps with ppp config via CLI and via GMS for 10 ppp interfaces from ppp0 -ppp9

    """

    def test_Z02VerifyMaxSupportedPppoeInterfaces(self):
        self.get_deployment_data()
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        self.step.genStep("Verify Max supported PPP interface on the appliance via CLI ")
        for i in range(11):
            self.config_pppoe_via_cli(config=True,name="ppp"+str(i))
            if i == 10:
                continue
            self.verifyPPPoE_virtual()
            self.config_pppoe_via_cli(config=False,name="ppp"+str(i))

        self.step.genStep("Verify Max supported PPP interface on the appliance via GMS")
        for i in range(11):
            if i == 10:   #VXOA-68480 | Able to configure ppp10 interface via restapi on gms although supported interfaces are only from ppp0 to ppp9
                continue
            self.config_pppoe_via_gms(config=True,name="ppp"+str(i)) # accpets ppp10 via restapi jira file pending
            self.verifyPPPoE_virtual()
            self.config_pppoe_via_gms(config=False,name="ppp"+str(i))

    def tearDown(self):
        try:
            self.uncofig_VR()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            self.restore_deployment()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
