import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_verify_remove_add_ipsec_tunnel
]
class TestVerifyVTIVerifyRemoveAddIpsecTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52930: VTI-19 Verify BGP session overs IPSEC after removing/adding IPSEC tunnel
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        #self.tgb = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')[0]
        #self.tgv = createSpecificTgInfos(['auto6-vr2tg'], params_match_rule='full')[0]

    def test_verify_vti_verify_remove_add_ipsec_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")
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

        self.step.genStep(("Configure static route to " + lab_credentials.get('ip_2507') + "/32 with vti0"))
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_2886')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2507')), asn=100, remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        output = ""
        num = 0
        for i in range(60):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2507')) in line and "Established" in line:
                        num = num + 1
                    if num == 1:
                        break

            if num == 1:
                break
            else:
                time.sleep(5)

        assert_true(num == 1, "Bgp neighbor not connected")

        self.step.genStep("Remove and add tunnel bgp_ipsec again associated VTI")
        self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        time.sleep(5)
        self.spsessions[1].execute("show tunnel summary")
        time.sleep(5)
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(30)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep(("Check BGP peer state after bgp_ipsec tunnel remove/add, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        output = ""
        num = 0
        for i in range(60):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2507')) in line and "Established" in line:
                        num = num + 1
                    if num == 1:
                        break

            if num == 1:
                break
            else:
                time.sleep(5)

        assert_true(num == 1, "Bgp neighbor not connected")

    def tearDown_Case(self):
        try:
            #self.tgv['tgsess'].execute("ip route del <redacted-ip>/24 via <redacted-ip> dev eth1")
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2886')))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




