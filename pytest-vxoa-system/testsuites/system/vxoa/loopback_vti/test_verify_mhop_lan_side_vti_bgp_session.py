import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_mhop_lan_side_vti_bgp_session
]
class TestVerifyMhopLANSideVTIBGP(SystemVxoaLoopbackVTITemp, TestCase):
    """
    Verify BGP session over Multihop LAN Side IPSec VTI 
    author: lab_user 
    """
    def init(self):
        self.ecvb_tun_src = self.tb_para['ecvb-lan3-ip']
        self.ecvb_vti0_ip = (lab_credentials.get('ip_2900'))
        self.vr_tun1_ip = (lab_credentials.get('ip_2901'))
        self.ecvb_asn = 100
        self.vr_asn = 900
        deleteTunnel(self.spsessions)

    def test_verify_mhop_lan_side_vti_bgp_session(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        self.vrs = createSpecificVRInfo(["auto6-vr10"])
        self.step.genStep("Configure VR10")
        self.config_vr10(self.vrs[0]["vr_sess"])

        self.step.genStep("Create IPSec tunnel on appliance")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=self.tb_para['ecvb-lan3-ip'], d_ip=self.tb_para['VR10-G1'], key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")
        self.step.genStep("Configure VTI interface")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=self.ecvb_vti0_ip, ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=self.ecvb_vti0_ip)

        self.spsessions[1].execute("ping %s -c 5" % self.vr_tun1_ip, timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        time.sleep(2)
        self.step.genInfo("Configure VR10 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=self.ecvb_vti0_ip, asn=self.vr_asn, remote_asn=self.ecvb_asn, via_loopback=False, from_interface="Tunnel1")
        self.configBGPAppliance(self.spsessions[1], router_id=self.ecvb_vti0_ip, neighbor=self.vr_tun1_ip, asn=self.ecvb_asn, remote_asn=self.vr_asn, vti_interface="vti0")

        time.sleep(10)
        self.verify_BGP_Session()

    def verify_BGP_Session(self):
        self.step.genStep("Check BGP peer state, local IP vti interface IP %s" % self.ecvb_vti0_ip)
        output = ""
        nbr_found = 0
        for i in range(30):
            logging.info("Try %s of 30" % (i + 1))
            output = self.spsessions[1].execute("show bgp neighbors")
            for line in output.split("\n"):
                if self.ecvb_vti0_ip in line and self.vr_tun1_ip in line and "Established" in line:
                    nbr_found = 1
                    break
            if nbr_found:
                break
            time.sleep(5)
        assert_true(nbr_found, "Neighbor %s not in Established state" % self.vr_tun1_ip)

        self.step.genStep("Check BGP learned route")
        for i in range(50):
            logging.info("Iteration: %s/50" % (i+1))
            output = self.spsessions[1].execute("show subnet bgp ipv4")
            num_next_hop = output.count(self.vr_tun1_ip)
            if num_next_hop < 3:
                time.sleep(5)
            else:
                break
        assert_true(num_next_hop >= 3)

    def tearDown_Case(self):
        self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=self.vr_asn)
        self.unconfigBGPAppliance(self.spsessions[1], nbr=self.vr_tun1_ip)
        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
        #self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'], loopback_ip=self.vr_loopback0_ip)
        list(map(lambda x: x.close(), self.spsessions))
        self.step.genStep("Unconfigure static route to VR on appliance")
        json_data = {}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        """
        self.step.genStep("Unconfigure static route to appliance on VR")
        cmd_list = ["conf t",
                    "no ip route %s 255.255.255.255 %s" % (self.tb_para['ecvb-lan3-ip'], self.tb_para['VR9-G2']),
                    "end", "write"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        """

