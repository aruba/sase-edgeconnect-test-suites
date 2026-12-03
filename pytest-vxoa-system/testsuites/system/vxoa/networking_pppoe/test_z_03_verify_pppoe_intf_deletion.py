import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_pppoe_temp import SystemVxoaPppoeTemp
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.test_z_03_verify_pppoe_intf_deletion
]
class testZ03VerifyPppoeIntfDeletion(SystemVxoaPppoeTemp, TestCase):

    """
    VXOA-xxxxx     TE-874 Automation coverage for PPPoE missing corner cases.
                   create pppoe interface through cli and verify functionality.
    author: Pavan JH

    Category/group:     systemtest_vxoa_pppoe,networking_pppoe_mini,test_z_03_verify_pppoe_intf_deletion
    Feature:            PPPoE
    CFD:                VXOA-23407,VXOA-53614,VXOA-53743 and TE-874
    Supported version:  NA

    Testcases:
    1.After deletion of ppp config, check deployment page, dynamic interfaces table, and routes/subnet table.
      it should be cleaned up from everywhere

    Steps:
    1. Configure PPPoE on wan0 interfaces of appliance ecv-B
    2. Configure PPPoE server on cisco VRs [rtrB1] device and PPPoE client on SP wan0  interface
    3. Check if the both wan0-ppp0 PPPoE interface are  up and Session is established
    4. Verify PPP interface status to be UP and has acquired IP on the ECVb appliance
    5. Verify PPP interface on the Interface Page on the ECVb appliance
    6. Verify PPP interface on the Route Page on the ECVb appliance
    7. Verify PPP interface on the Deploymen Page on the ECVb appliance
    8. Delete the PPP interface from ECVB appliance
    9. Verify that ppp interface is removed and IP is cleaned up on  Interface, Route, Deployment Page
    10. Re-add/Configure the PPP interface from ECVB appliance
    11. Verify Steps 4,5,6,7
    """

    def test_Z03VerifyPppoeIntfDeletion(self):
        self.get_deployment_data()
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Create PPP interface and verify PPP ,Intf page,route page,deployment page")
        self.config_pppoe_via_gms()
        self.update_deployment_with_pppoe()
        self.verifyPPPoE_virtual()
        self.verify_ppp_in_intf_page()
        self.verify_ppp_in_route_page()
        self.verify_ppp_deploy_page()

        self.step.genStep("Delete PPP interface and verify PPP ,Intf page,route page,deployment page")
        self.config_pppoe_via_gms(config=False)
        self.verify_ppp_in_intf_page(config=False)
        self.verify_ppp_in_route_page(config=False)
        self.verify_ppp_deploy_page(config=False)

        self.step.genStep("Re-add PPP interface and verify PPP ,Intf page,route page,deployment page")
        self.config_pppoe_via_gms()
        self.update_deployment_with_pppoe()
        self.verifyPPPoE_virtual()
        self.verify_ppp_in_intf_page()
        self.verify_ppp_in_route_page()
        self.verify_ppp_deploy_page()

    def tearDown(self):
        try:
            self.uncofig_VR()
            self.step.genStep('Close VRs.')
            self.config_pppoe_via_gms(config=False)
            self.verify_ppp_in_intf_page(config=False)
            self.verify_ppp_in_route_page(config=False)
            self.verify_ppp_deploy_page(config=False)
            clearAllVRInfo(self.vrs)
            self.step.genStep("Remove PPPoE interface %s" % self.pppoe_name)
            self.restore_deployment()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
