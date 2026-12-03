import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_static_route_use_vti
]
class TestVerifyVTIStaticRouteUseVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52922: VTI-11 Verify route state tied to VTI state when static route used VTI
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgb = createSpecificTgInfos(['auto6-tgb'], params_match_rule='full')[0]

    def test_verify_vti_static_route_use_vti(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])

        #createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface=""):
        self.step.genStep("Use command below to configure VTI interface")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")

        self.step.genStep("Check show interfaces commands on CLI")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep(("Configure loopback with " + lab_credentials.get('ip_2507') + "/32 on VR2"))
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])

        self.step.genInfo("Configure ip route to vr loopback on appliance with vti0")
        # self.spsessions[1].execute("subnet <redacted-ip>/32 interface vti0")
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            ("0.0.0.0"): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genStep("Configure ip route to tgb eth1 ip on VR2 with Tunnel1")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255 Tunnel1")])

        self.step.genStep(("Ping from TGb to " + lab_credentials.get('ip_2507')))
        output = ""
        for i in range(10):
            output = self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_2507') + " -c 5"), timeout=20)
            self.step.genInfo(output)
            if ("64 bytes from " + lab_credentials.get('ip_2507')) in output:
                break
            else:
                time.sleep(5)
        assert_true(("64 bytes from " + lab_credentials.get('ip_2507')) in output)

    def tearDown_Case(self):
        try:
            # self.spsessions[1].execute("no subnet <redacted-ip>/32 interface vti0")
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255 Tunnel1")])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




