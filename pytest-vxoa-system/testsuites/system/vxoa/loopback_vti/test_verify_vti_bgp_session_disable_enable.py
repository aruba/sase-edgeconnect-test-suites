import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_bgp_session_disable_enable
]
class TestVerifyVTIVerifyBGPDisableEnable(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52928: VTI-17 Verify BGP session overs IPSEC after disable/enable BGP on SP and peer
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)

    def test_verify_vti_bgp_session_disable_enable(self):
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
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_1493')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)
        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2507')), asn=100, remote_asn=100, vti_interface="vti0")

        self.verify_BGP_Session()

        self.step.genStep("Disable, Enable BGP on Peer VR2")
        self.configureBGPState(self.vrs[0]['vr_sess'], state=False, session_type="vr")
        time.sleep(10)
        self.configureBGPState(self.vrs[0]['vr_sess'], state=True, session_type="vr")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        self.verify_BGP_Session()

        self.step.genStep("Disable/Enable BGP on SP")
        self.configureBGPState(self.spsessions[1], state=False, session_type="app")
        time.sleep(10)
        self.configureBGPState(self.spsessions[1], state=True, session_type="app")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        self.verify_BGP_Session()

    def configureBGPState(self, session, state=True, session_type="vr"):
        if session_type == 'vr':
            self.step.genInfo("Configure vr bgp state to %s" % state)
            if not state:
                session.execute("configure terminal")
                session.execute("router bgp 100")
                session.execute(("no neighbor " + lab_credentials.get('ip_2884')))
                session.execute("end")
                session.execute("write")
            else:
                session.execute("configure terminal")
                session.execute("router bgp 100")
                session.execute(("neighbor " + lab_credentials.get('ip_2884') + " remote-as 100"))
                session.execute(("neighbor " + lab_credentials.get('ip_2884') + " update-source loopback 0"))  # use loopback to reach neighbor
                session.execute(("neighbor " + lab_credentials.get('ip_2884') + " ebgp-multihop 3"))
                session.execute("end")
                session.execute("write")

        if session_type == 'app':
            self.step.genInfo("Configure appliance bgp state to %s" % state)
            command = "bgp enable" if state else "bgp disable"
            session.execute(command)

    def verify_BGP_Session(self):
        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        output = ""
        for i in range(60):
            output = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in output:
                break
            else:
                time.sleep(5)
        assert_true((lab_credentials.get('ip_2884')) in output and "Established" in output)

        self.step.genStep("Check BGP learned route")
        output = self.spsessions[1].execute("show subnet bgp ipv4")
        for i in range(50):
            logging.info("Iteration: %s/50" % (i+1))
            output = self.spsessions[1].execute("show subnet bgp ipv4")
            num_next_hop = output.count((lab_credentials.get('ip_2507')))
            if num_next_hop < 5:
                time.sleep(5)
            else:
                break
        assert_true(num_next_hop >= 5)

    def tearDown_Case(self):
        try:
            self.removeRouteMaps(self.sps[1])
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




