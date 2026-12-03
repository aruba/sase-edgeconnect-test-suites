import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_creation_cli_restapi
]
class TestVerifyVTICreationCLI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52913: VTI-1 Verify VTI creation from CLI and Web-UI
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_creation_cli_restapi(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.step.genStep("Use command below to configure VTI interface")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genInfo("Delete interface vti0")
        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")

        self.step.genStep("Create vti1 using RESTAPI")
        self.createVTIInterfaceRestAPI(self.sps[1], local_ip=(lab_credentials.get('ip_2885')), ipsec_tunnel="bgp_ipsec", vti_interface="vti1")

        self.step.genStep("Check VTI interfaces on CLI and RESTAPI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2885')))
        # TBA: Above verifyVTIInterface verifies VTI interface status through CLI, need to write one for RESTAPI

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

    def tearDown_Case(self):
        try:
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




