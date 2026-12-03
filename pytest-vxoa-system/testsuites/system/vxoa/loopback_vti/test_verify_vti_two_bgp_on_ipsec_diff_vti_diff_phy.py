import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_two_bgp_on_ipsec_diff_vti_diff_phy
]
class TestVerifyVTIVerifyVTITwoBGPOnIpsecDiffVTIDiffPhy(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52934: VTI-26 Verify two BGP session overs IPSEC with different VTI and physical interfaces
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_two_bgp_on_ipsec_diff_vti_diff_phy(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4", "auto6-vr3"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.configVRDisablePaging(self.vrs[2]["vr_sess"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]['vr_sess'])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec1", s_ip=(lab_credentials.get('ip_1497')), d_ip=(lab_credentials.get('ip_1498')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec1")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2890')), ipsec_tunnel="bgp_ipsec1", vti_interface="vti1")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2890')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2891') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel bgp_ipsec1 ipsec sas")
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep(("Configure static route to " + lab_credentials.get('ip_2507') + "/32 with vti0 and to " + lab_credentials.get('ip_2508') + "/32 with vti1"))
        loopback_cli = ["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2507') + " 255.255.255.0"), "end", "write"]
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)
        loopback_cli = ["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2508') + " 255.255.255.0"), "end", "write"]
        self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)

        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_2886')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}},
                                (lab_credentials.get('ip_2508') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_2891')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}}
                                }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        time.sleep(10)
        self.step.genInfo("Configure VR2/VR4 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=50, remote_asn=100)
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2890')), asn=100, remote_asn=100)

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=50, vti_interface="vti0")
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2508')), remote_asn=100, vti_interface="vti1")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        output = ""
        num = 0
        for i in range(30):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2507')) in line and "Established" in line:
                        num = num + 1
                    if (lab_credentials.get('ip_2890')) in line and (lab_credentials.get('ip_2508')) in line and "Established" in line:
                        num = num + 1
                    if num == 2:
                        break

            if num == 2:
                break
            else:
                time.sleep(5)

        assert_true(num == 2, "Not all neighbors connected")

    def config_Loopback_VR(self, vrsession, cmds = []):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    def tearDown_Case(self):
        try:
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=50)
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2886')))
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2891')))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec1")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.unconfig_Loopback_VR(self.vrs[1]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

