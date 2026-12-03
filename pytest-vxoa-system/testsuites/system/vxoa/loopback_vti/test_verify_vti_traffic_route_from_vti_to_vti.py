import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_traffic_route_from_vti_to_vti
]
class TestVerifyVTIVerifyVTITrafficRouteFromVTIToVTI(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52940: VTI-31 Verify traffic routed from VTI interface to VTI interface
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgs_info = createSpecificTgInfos(['auto6-tgb3', 'auto6-tgb2'], params_match_rule='full')

    def test_verify_vti_traffic_route_from_vti_to_vti(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        """
        1.Create IPSEC Tunnel between VR7 and ECVB
        2.Create IPSEC Tunnel between VR6 and ECVB
        3.Configure VTI interfaces on ECVB
        interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel ecvb_vr7_ipsec
        interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel ecvb_vr6_ipsec
        4.Configure EBGP session between VTI7 ECVB and VR7
        5.Configure IBGP session between VTI6 ECVB and VR6
        6.Create loopback interface <redacted-ip>/24 on VR7
        7.Create loopback interface <redacted-ip>/24 on VR4
        8.Make sure VR7 and VR6 learn routes for loopback IP of each other
        9.EVB should have route for both loopback
        10.Then ping from tgb3 to tgb2 and vice-versa to validate this test case, this is traffic going between VTI to VTI.
        """

        self.vrs = createSpecificVRInfo(["auto6-vr7", "auto6-vr6"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR7")
        self.config_vr7(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR6")
        self.config_vr6(self.vrs[1]["vr_sess"])

        self.step.genStep("Configure ipsec and VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="ecvb_vr7_ipsec", s_ip=(lab_credentials.get('ip_1503')), d_ip=(lab_credentials.get('ip_1504')), key="ecorg")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="ecvb_vr6_ipsec", s_ip=(lab_credentials.get('ip_1499')), d_ip=(lab_credentials.get('ip_1500')), key="ecorg")

        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="ecvb_vr7_ipsec")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="ecvb_vr6_ipsec")

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2895')), ipsec_tunnel="ecvb_vr7_ipsec", vti_interface="vti7", interface_type="wan")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2893')), ipsec_tunnel="ecvb_vr6_ipsec", vti_interface="vti6", interface_type="lan")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti7", ip_address=(lab_credentials.get('ip_2895')))
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti6", ip_address=(lab_credentials.get('ip_2893')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2896') + " -c 5"), timeout=10)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2894') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel ecvb_vr7_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel ecvb_vr6_ipsec ipsec sas")
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep("Configure loopback devices on VR7 and VR6")
        loopback_cli = ["conf t", "no interface Loopback0", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2428') + " 255.255.255.255"), "end", "write"]
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)
        loopback_cli = ["conf t", "no interface Loopback0", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2374') + " 255.255.255.255"), "end", "write"]
        self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)

        self.step.genInfo("Configure VR7 & VR6 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2895')), asn=200, remote_asn=100, via_loopback=False, from_interface="Tunnel1")
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2893')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])

        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2895')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2896')), remote_asn=200, vti_interface="vti7")
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2894')), remote_asn=100, vti_interface="vti6")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2895') + " and " + lab_credentials.get('ip_2893')))
        output = ""
        num = 0
        for i in range(30):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2895')) in line and (lab_credentials.get('ip_2896')) in line and "Established" in line:
                        num = num + 1
                    if (lab_credentials.get('ip_2893')) in line and (lab_credentials.get('ip_2894')) in line and "Established" in line:
                        num = num + 1
                    if num == 2:
                        break

            if num == 2:
                break
            else:
                time.sleep(5)

        assert_true(num == 2, "Not all neighbors connected")

        time.sleep(30)

        self.verify_subnet()
        self.verify_vr_learn_subnet()
        self.verifyFlow()

    def verify_vr_learn_subnet(self):
        output = self.vrs[0]['vr_sess'].execute("show bgp *")
        lines = output.splitlines()
        found = 0
        for line in lines:
            if (lab_credentials.get('ip_2374')) in line and (lab_credentials.get('ip_2895')) in line:
                found = found + 1
        assert_true(found == 1, "vr7 not learnt vr6 loopback ip")

        output = self.vrs[1]['vr_sess'].execute("show bgp *")
        lines = output.splitlines()
        found = 0
        for line in lines:
            # If next-hop-self is enabled on ECVB for the bgp peer vr6 <redacted-ip>
            # auto6-ecvb (config) #  bgp segment 0 neighbor <redacted-ip> next-hop-self enable
            # Then <redacted-ip> learn via <redacted-ip>, otherwise via <redacted-ip>
            if (lab_credentials.get('ip_2428')) in line and (lab_credentials.get('ip_2896')) in line:
                found = found + 1
        assert_true(found == 1, "vr6 not learnt vr7 loopback ip")

    def verify_subnet(self):
        self.step.genStep("ECVB learnt loopback IPs of VR7 and VR6")
        find_subnet = 0
        for i in range(30):
            find_subnet = 0
            output = self.spsessions[1].execute("show subnet dump")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_2428')) in line and "UP" in line and "vti7" in line:
                    find_subnet = find_subnet + 1
                if (lab_credentials.get('ip_2374')) in line and "UP" in line and "vti6" in line:
                        find_subnet = find_subnet + 1
                if find_subnet == 2:
                    break
            if find_subnet == 2:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 2, "VR7/VR6 loopback subnet not learned via bgp")

        find_subnet = 0
        for i in range(30):
            find_subnet = 0
            output = self.spsessions[1].execute("show subnet bgp")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_2428')) in line and "LRN_BGP" in line:
                    find_subnet = find_subnet + 1
                if (lab_credentials.get('ip_2374')) in line and "LRN_BGP" in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 2:
                    break
            if find_subnet == 2:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 2, "VR7/VR6 loopback subnet not learned via bgp")

    def verifyFlow(self):
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2374') + " &"))
        self.tgs_info[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_2428') + " &"))
        time.sleep(2)
        find = False
        for i in range(20):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_2374')), (lab_credentials.get('ip_1505'))], other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if 'wan2' in json_data["Ingress interface"].lower() and 'lan1' in json_data["Egress interface"].lower() and \
                        "ecvb_vr7_ipsec" in json_data["WAN routing"].lower() and 'ecvb_vr6_ipsec' in json_data["LAN routing"].lower():
                        find = True
                        break
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find, "There is no expected passthrough flow for tgb3")

        find = False
        for i in range(20):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_2428')), (lab_credentials.get('ip_1502'))], other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if 'lan1' in json_data["Ingress interface"].lower() and 'wan2' in json_data["Egress interface"].lower() and \
                        "ecvb_vr7_ipsec" in json_data["WAN routing"].lower() and 'ecvb_vr6_ipsec' in json_data["LAN routing"].lower():
                        find = True
                        break
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find, "There is no expected passthrough flow for tgb2")


    def config_Loopback_VR(self, vrsession, cmds = []):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    def tearDown_Case(self):
        try:
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2896')))
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2894')))
            #self.spsessions[1].execute("no bgp neighbor <redacted-ip>")
            #self.spsessions[1].execute("no bgp neighbor <redacted-ip>")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti7")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti6")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="ecvb_vr7_ipsec")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="ecvb_vr6_ipsec")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.unconfig_Loopback_VR(self.vrs[1]['vr_sess'])
            #loopback_cli = ["conf t", "no ip route 0.0.0.0 0.0.0.0 <redacted-ip>", "end"]
            #self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)
            #loopback_cli = ["conf t", "no ip route 0.0.0.0 0.0.0.0 <redacted-ip>", "end"]
            #self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
