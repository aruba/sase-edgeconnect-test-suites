import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_to_vti_packet_routing
]
class TestVerifyVTIVerifyVTIToVTIPacketRouting(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52935: VTI-27 Verify VTI to VTI (wan interfaces behind VTI) packet routing
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tgv = createSpecificTgInfos(['auto6-vr2tg'], params_match_rule='full')[0]

    def test_verify_vti_to_vti_packet_routing(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan0 and vr2
        # Configure ipsec tunnel between ecvb-wan1 and vr4
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]["vr_sess"])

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

        self.step.genStep(("Configure static route " + lab_credentials.get('ip_2507') + "/32 with vti0 to vr2 & " + lab_credentials.get('ip_2508') + "/32 with vti1 to vr4"))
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
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2890')), asn=50, remote_asn=100)

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route 0.0.0.0 0.0.0.0 <redacted-ip>"])
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=100, vti_interface="vti0")
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2508')), remote_asn=50, vti_interface="vti1")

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

        self.step.genStep(("ECVB learnt " + lab_credentials.get('ip_1486') + "/24 and " + lab_credentials.get('ip_1516') + "/24 routes"))
        time.sleep(10)

        find_subnet = 0
        for i in range(20):
            find_subnet = 0
            output = self.spsessions[1].execute("show subnet dump")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_1486') + "/24") in line and "UP" in line and "vti0" in line:
                    find_subnet = find_subnet + 1
                if (lab_credentials.get('ip_1516') + "/24") in line and "UP" in line and "vti1" in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 2:
                    break
            if find_subnet == 2:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 2, "Specific subnet is not learned via bgp")

        loopback_cli = ["conf t", ("ip route " + lab_credentials.get('ip_1516') + " 255.255.255.0 Tunnel1"), "end", "write"]
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)

        self.step.genStep(("Ping " + lab_credentials.get('ip_1518') + " from vr2tga"))
        self.tgv["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1518') + " &"), timeout=2)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1518'))], from_tunnel="bgp_ipsec", to_tunnel="bgp_ipsec1")
        self.tgv["tgsess"].execute("killall ping")

        #loopback_cli = ["conf t", "ip route <redacted-ip> 255.255.255.0 Tunnel1", "end", "write"]
        #self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)

        self.step.genStep(("Ping " + lab_credentials.get('ip_1487') + " from ecva"))
        self.spsessions[0].execute(("ping " + lab_credentials.get('ip_1487') + " -I wan1"), timeout=2)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1517'))], from_tunnel="bgp_ipsec1", to_tunnel="bgp_ipsec")
        self.spsessions[0].execute('\003')


    def verifyTraffic(self, ips=[], from_tunnel="", to_tunnel=""):
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)
        find_hair1 = False
        find_hair2 = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and from_tunnel == json_data["Rx Action"] and "LAN routing" in list(json_data.keys()) and 'HAIRPIN1' in json_data["LAN routing"]:
                        find_hair1 = True
                    if "Rx Action" in list(json_data.keys()) and to_tunnel == json_data["Rx Action"] and "LAN routing" in list(json_data.keys()) and 'HAIRPIN2' in json_data["LAN routing"]:
                        find_hair2 = True
            if find_hair1 and find_hair2:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)

        assert_true(find_hair1 and find_hair2)

    def config_Loopback_VR(self, vrsession, cmds = []):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")
        session.execute("write")

    def tearDown_Case(self):
        try:
            self.tgv["tgsess"].execute("killall ping")
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=50)
            self.spsessions[0].execute('\003')
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti1")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec1")
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.unconfig_Loopback_VR(self.vrs[1]['vr_sess'])
            loopback_cli = ["conf t", ("no ip route " + lab_credentials.get('ip_1516') + " 255.255.255.0 Tunnel1"), "end", "write"]
            self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)
            loopback_cli = ["conf t", ("no ip route " + lab_credentials.get('ip_1486') + " 255.255.255.0 Tunnel1"), "end", "write"]
            self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

