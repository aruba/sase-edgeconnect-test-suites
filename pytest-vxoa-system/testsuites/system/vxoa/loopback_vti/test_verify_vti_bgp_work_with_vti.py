import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_bgp_work_with_vti
]
class TestVerifyVTIBGPWorkWithVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52923: VTI-12 Verify BGP traffic, when anchored on VTI, must take the tunnel associated with the VTI and not the passthrough tunnel
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgb = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')[0]

    def test_verify_vti_bgp_work_with_vti(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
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

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2886')), asn=100, remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        for i in range(60):
            num = 0
            logging.info("Iteration: %s/60; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2886')) in line and "Established" in line:
                        num = num + 1
                    if num == 1:
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbor not in Established state")

        self.step.genStep("Check BGP learned route")
        output = self.spsessions[1].execute("show subnet bgp ipv4")
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show subnet bgp ipv4")
            num_next_hop = output.count((lab_credentials.get('ip_2886')))
            if num_next_hop < 5:
                time.sleep(5)
            else:
                break
        assert_true(num_next_hop >= 5)

    def tearDown_Case(self):
        try:
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            #self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




