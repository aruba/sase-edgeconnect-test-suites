import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_wan_lan_interface_two_vti_interfaces_end_to_end
]
class TestVerifyVTIVerifyVTIWanLanInterfaceTwoVTIInterfacesEndToEnd(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52944: VTI-34 Verify WAN & LAN interface with two VTI interfaces and end to end(page 64)
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgs = createSpecificTgInfos(['auto6-tgb3', 'auto6-tgb4'], params_match_rule='full')

    def test_verify_vti_wan_lan_interface_two_vti_interfaces_end_to_end(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan2 and vr7
        # Configure ipsec tunnel between ecvb-lan2 and vr8
        self.vrs = createSpecificVRInfo(["auto6-vr7", "auto6-vr8"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR8")
        self.config_vr8(self.vrs[1]['vr_sess'])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="ipsec_vr7", s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="ipsec_vr8", s_ip=(lab_credentials.get('ip_1506')), d_ip=(lab_credentials.get('ip_1507')), key="ecorg")

        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="ipsec_vr7")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="ipsec_vr8")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel="ipsec_vr7", vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2897')), ipsec_tunnel="ipsec_vr8", vti_interface="vti1", interface_type="lan")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2895')))
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti1", ip_address=(lab_credentials.get('ip_2897')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"), timeout=10)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2898') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel ipsec_vr7 ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel ipsec_vr8 ipsec sas")
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Configure static route with vti0 and vti1 on ecvb")
        json_data = {"prefix": {(lab_credentials.get('ip_1505') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_2896')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}},
                                (lab_credentials.get('ip_1509') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_2898')): {"interface": {"vti1": {"dir": "ANY", "metric": 50}}}}}}}

        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure VR2/VR4 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2895')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2897')), asn=50, remote_asn=100, via_loopback=False, from_interface="Tunnel1")

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", "ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", "ip route <redacted-ip> 255.255.255.255 Tunnel1"])

        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2895')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2896')), remote_asn=100, vti_interface="vti0")
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2898')), remote_asn=50, vti_interface="vti1")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2895')))

        num = 0
        for i in range(30):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2895')) in line and (lab_credentials.get('ip_2896')) in line and "Established" in line:
                        num = num + 1
                    if (lab_credentials.get('ip_2897')) in line and (lab_credentials.get('ip_2898')) in line and "Established" in line:
                        num = num + 1
                    if num == 2:
                        break

            if num == 2:
                break
            else:
                time.sleep(5)

        assert_true(num == 2, "Not all neighbors connected")

        self.step.genStep(("Ping " + lab_credentials.get('ip_1509') + " from tgb3"))
        self.tgs[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1509') + " &"), timeout=2)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1505')), (lab_credentials.get('ip_1509'))], from_tunnel="ipsec_vr7", to_tunnel="ipsec_vr7")
        self.tgs[0]["tgsess"].execute("killall ping")

        self.step.genStep(("Ping " + lab_credentials.get('ip_1505') + " from tgb4"))
        self.tgs[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1505') + " &"), timeout=2)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1505')), (lab_credentials.get('ip_1509'))], from_tunnel="ipsec_vr7", to_tunnel="ipsec_vr7")
        self.tgs[1]["tgsess"].execute("killall ping")


    def verifyTraffic(self, ips=[], from_tunnel="", to_tunnel=""):
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and to_tunnel == json_data["Rx Action"] and "Tx Action" in list(json_data.keys()) and from_tunnel == json_data["Tx Action"]:
                        find = True
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)

        assert_true(find, "There is no expected flow.")

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")
        session.execute("write")

    def tearDown_Case(self):
        try:
            for tgs in self.tgs:
                tgs["tgsess"].execute("killall ping")

            #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["no ip route <redacted-ip> 255.255.255.255 Tunnel1",
            #                                                   "no ip route <redacted-ip> 255.255.255.255 Tunnel1"])
            #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["no ip route <redacted-ip> 255.255.255.255 Tunnel1",
            #                                                   "no ip route <redacted-ip> 255.255.255.255 Tunnel1"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=50)

            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2896')))
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2898')))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="ipsec_vr7")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="ipsec_vr8")

            list(map(lambda x: x.close(), self.spsessions))
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
