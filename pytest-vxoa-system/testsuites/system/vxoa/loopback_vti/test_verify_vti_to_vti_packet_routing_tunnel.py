import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_to_vti_packet_routing_tunnel
]
class TestVerifyVTIVerifyVTIToVTIPacketRoutingTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52936: VTI-27-2 Verify VTI to VTI (wan interfaces behind VTI) packet routing, page 36
    author: ytan
    """
    def init(self):
        self.tgv = createSpecificTgInfos(['auto6-vr2tg'], params_match_rule='full')[0]
        self.ipsec_tunnelname = "ipsec_" + genRandomChar("alphabet", 8)

    def test_verify_vti_to_vti_packet_routing_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan0 and vr2
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4", "auto6-vr3"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        self.configVRDisablePaging(self.vrs[2]["vr_sess"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]["vr_sess"])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(30)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnelname)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnelname, vti_interface="vti0")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnelname)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genStep(("Configure loopback with " + lab_credentials.get('ip_2507') + "/32 on VR2"))
        loopback_cli = ["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2507') + " 255.255.255.0"), "end", "write"]
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)

        self.step.genStep(("Configure static route to VR2 " + lab_credentials.get('ip_2507') + "/32 with vti0"))
        self.spsessions[1].execute(("subnet " + lab_credentials.get('ip_2507') + "/32 segment Default nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_1493')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        time.sleep(10)
        self.step.genInfo("Configure VR2/VR4 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)

        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_2884') + " 255.255.255.255 Tunnel1")])
        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("ip route 0.0.0.0 0.0.0.0 " + lab_credentials.get('ip_1497'))])
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        num = 0
        for i in range(40):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2507')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)

        assert_true(num == 1, "Neighbors not connected")

        self.step.genStep(("ECVB learnt " + lab_credentials.get('ip_1486') + "/24"))
        time.sleep(10)

        find_subnet = 0
        for i in range(10):
            find_subnet = 0
            output = self.spsessions[1].execute("show subnet dump")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_1486') + "/24") in line and "UP" in line and "vti0" in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 1:
                    break
            if find_subnet == 1:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 1, "Specific subnet is not learned via bgp")

        self.step.genStep(("Ping " + lab_credentials.get('ip_1498') + " from vr2tga"))
        self.spsessions[1].execute("active-flows reset-all")
        self.tgv["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1498') + " &"), timeout=2)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1498'))], from_tunnel=self.ipsec_tunnelname, to_tunnel="through")
        self.tgv["tgsess"].execute("killall ping")

        self.step.genStep(("Ping " + lab_credentials.get('ip_1487') + " from vr4"))
        self.spsessions[1].execute("active-flows reset-all")
        self.vrs[1]['vr_sess'].execute(("ping " + lab_credentials.get('ip_1487') + " repeat 1000"), timeout=2)
        # Since <redacted-ip>_84107 lan routing changed to hair_ping
        # self.verifyTrafficCommon(ips=["<redacted-ip>", "<redacted-ip>"], from_tunnel="pass-through", lan_routing=self.ipsec_tunnelname)
        self.verifyTrafficCommon(ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1498'))], from_tunnel="through")
        self.verifyTrafficCommon(ips=[(lab_credentials.get('ip_1498')), (lab_credentials.get('ip_1487'))], from_tunnel="through")

        self.spsessions[0].execute('\003')


    def verifyTraffic(self, ips=[], from_tunnel="", to_tunnel=""):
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
                    if ("Rx Action" in list(json_data.keys()) and to_tunnel in json_data["Rx Action"] and "LAN routing" in list(json_data.keys())
                            and 'HAIRPIN2' in json_data["LAN routing"]):
                        find_hair2 = True
            if find_hair1 and find_hair2:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find_hair1 and find_hair2, "There is no expected flow on ecvb")

    def verifyTrafficCommon(self, ips=[], from_tunnel="", lan_routing=""):
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and from_tunnel in json_data["Rx Action"] and "Tx Action" in list(json_data.keys()) and from_tunnel in json_data["Tx Action"] and lan_routing in json_data["LAN routing"]:
                        find = True
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)

        assert_true(find, "There is no expected flow on ecvb")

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
            self.removeRouteMaps(self.sps[1])
            self.spsessions[1].execute(("no subnet " + lab_credentials.get('ip_2507') + "/32 segment Default nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            clearAllVRInfo(self.vrs)
            self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            loopback_cli = ["conf t", ("no ip route 0.0.0.0 0.0.0.0 " + lab_credentials.get('ip_1497')), "end", "write"]
            self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

