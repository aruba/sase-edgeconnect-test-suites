import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_creation_down_up_interface
]
class TestVerifyVTICreationDownUpInterface(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52916: VTI-4 Verify VTI interface after shut/no shut
    Comments: This test case is not stable: https://jira.example.com/browse/VXOA-51254
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_creation_down_up_interface(self):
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

        self.step.genInfo("Use command below to shutdown interface")
        self.spsessions[1].execute("interface vti0 shutdown")
        time.sleep(10)
        actual_got = 0
        for i in range(10):
            self.step.genInfo("Check show interfaces commands on CLI")
            output = self.spsessions[1].execute("show interface vti0")
            lines = output.splitlines()
            actual_got = 0
            for line in lines:
                if 'admin up' in line.lower() and "no" in line.lower():
                    actual_got = actual_got + 1
                if 'link up' in line.lower() and "no" in line.lower():
                    actual_got = actual_got + 1
            if actual_got == 2:
                break
            else:
                time.sleep(10)

        assert_true(actual_got == 2, "vti interface is not down after manual shutdown")

        self.step.genStep("Use command below to bring up interface")
        self.spsessions[1].execute("no interface vti0 shutdown")

        self.step.genStep("Check interface is up again")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

    def tearDown_Case(self):
        try:
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




