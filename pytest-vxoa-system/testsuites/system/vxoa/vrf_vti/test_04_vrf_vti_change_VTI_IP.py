import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_vrf_vti_change_VTI_IP
]
class TestVRFVTIChangeVTIIP(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-57708:Testcase to check vrf vti configuration after VTI IP Change.VRF,VTI,IPSEC,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_04_vrf_vti_change_VTI_IP(self):

        #Changing IP address of VTI
        
        self.step.genStep(("###############Changing VTI 61 IP From " + lab_credentials.get('ip_3055') + " to " + lab_credentials.get('ip_3056') + "#######"))

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_3056')), ipsec_tunnel="IPSEC_VR6",
                                   vti_interface="vti61", interface_type="lan", zone_name="Default", vrf_name=self.Non_Def_vrf_names[1])

        self.step.genStep("############# Verify IP Change on VTI61 ###########")

        time.sleep(10)

        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti61", ip_address=(lab_credentials.get('ip_3056')))