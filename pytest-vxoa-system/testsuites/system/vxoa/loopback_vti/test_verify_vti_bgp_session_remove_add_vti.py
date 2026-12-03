import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_bgp_session_remove_add_vti
]
class TestVerifyVTIVerifyBGPRemoveAddVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52929: VTI-18 Verify BGP session overs IPSEC after removing/adding VTI interface
    author: ytan
    https://jira.example.com/browse/VXOA-50070
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_bgp_session_remove_add_vti(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.step.genStep("Configure VTI interfaces")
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

        self.step.genStep(("Configure static route " + lab_credentials.get('ip_2507') + "/32 with vti0"))
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_1493')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)

        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2507')), asn=100, remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        output = ""
        for i in range(100):
            logging.info("Iteration: %s/100; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_2884')) in output and "Established" in output)

        self.step.genStep("Check BGP learned route")
        output = self.spsessions[1].execute("show subnet bgp ipv4")
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
            output = self.spsessions[1].execute("show subnet bgp ipv4")
            num_next_hop = output.count((lab_credentials.get('ip_2507')))
            if num_next_hop < 5:
                time.sleep(5)
            else:
                break
        assert_true(num_next_hop >= 5)

        self.step.genStep("Remove and add VTI interface again associated to VR2_IPSEC2")
        self.spsessions[1].execute("no interface vti0 virtual vti")
        time.sleep(2)
        self.spsessions[1].execute("show interfaces vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        # https://jira.example.com/browse/VXOA-50070
        # self.spsessions[1].execute("no subnet <redacted-ip>/32 nexthop <redacted-ip> interface vti0")
        # self.spsessions[1].execute("subnet <redacted-ip>/32 nexthop <redacted-ip> interface vti0")
        time.sleep(2)
        output = ""
        for i in range(100):
            output = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_2884')) in output and "Established" in output)

    def tearDown_Case(self):
        try:
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




