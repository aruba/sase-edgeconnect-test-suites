import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_pppoe_temp import SystemVxoaPppoeTemp
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_z_04_verify_pppoe_intf_for_mgmt_services
]
class testZ04VerifyPppoeIntfForMgmtServices(SystemVxoaPppoeTemp, TestCase):

    """
    VXOA-xxxxx     TE-874 Automation coverage for PPPoE missing corner cases.
                   create pppoe interface through cli and verify functionality.
    author: Pavan JH

    Category/group:     systemtest_vxoa_pppoe,networking_pppoe_mini,test_z_04_verify_pppoe_intf_for_mgmt_services
    Feature:            PPPoE
    CFD:                VXOA-59438 and TE-874
    Supported version:  NA

    Testcases:
    1. Verify PPPoE interface for all management services

    Steps:
    1. Configure PPPoE on wan0 interfaces of appliance ecv-B
    2. Configure PPPoE server on cisco VRs [rtrB1] device and PPPoE client on SP wan0  interface
    3. Check if the both wan0-ppp0 PPPoE interface are  up and Session is established
    4. Verify PPP interface status to be UP and has acquired IP on the ECVb appliance
    5. Verify PPPoE interface for all management services
    """

    def test_Z04VerifyPppoeIntfForMgmtServices(self):
        self.get_deployment_data()
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)
        self.config_pppoe_via_gms()
        self.update_deployment_with_pppoe()
        self.verifyPPPoE_virtual()
        self.verify_ppp_on_mgmt_services()
        self.config_pppoe_via_gms(config=False)
        self.verify_ppp_on_mgmt_services(config=False)

    def tearDown(self):
        try:
            self.uncofig_VR()
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
            self.restore_deployment()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
