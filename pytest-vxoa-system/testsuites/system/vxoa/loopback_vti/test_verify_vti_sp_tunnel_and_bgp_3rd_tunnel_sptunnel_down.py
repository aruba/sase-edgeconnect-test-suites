import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel_sptunnel_down
]
class TestVerifyVTIVerifySPTunnelBGP3rdTunnelSPTunnelDown(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52938: VTI-29 Verify SP tunnel (MPLS) and tunnel BGP-over-IPSEC (internet) - SP tunnel admin down
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.ipsec_tunnelname = "bgp_ipsec"
        self.tga = createSpecificTgInfos(['auto6-tga'], params_match_rule='full')[0]

    def test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel_sptunnel_down(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan0 and vr2
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]['vr_sess'])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(5)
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

        self.step.genStep(("Configure loopback0 interface with " + lab_credentials.get('ip_2507') + "/24 on VR2"))
        loopback_cli = ["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2507') + " 255.255.255.0"), "end", "write"]
        self.config_Loopback_VR(self.vrs[0]["vr_sess"], cmds=loopback_cli)

        self.step.genStep(("Configure static route to VR2 " + lab_credentials.get('ip_2507') + "/32 with vti0"))
        #self.spsessions[1].execute("subnet <redacted-ip>/32 segment Default nexthop <redacted-ip> interface vti0")
        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_1493')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        time.sleep(10)
        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")

        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)
        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", "no ip route <redacted-ip> 255.255.255.0 Tunnel0"])

        self.step.genStep("Configure bgp with vr2 on ecvb via vti0")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=100, vti_interface="vti0")

        self.createTunnels(self.spsessions, [[(lab_credentials.get('ip_1517')), (lab_credentials.get('ip_1497'))]], "udp")

        self.step.genStep("Configure to allow bgp learnt route adv to SDWAN peer")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 match matchstr src_proto:bgp")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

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

        self.verify_subnet()
        self.verify_flow()

    def verify_flow(self):
        self.tga["tgsess"].execute("killall ping")
        self.tga["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1487') + " &"))
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1487'))], from_tunnel=self.tunnel_names[0][0], to_tunnel=self.tunnel_names[0][0], other_app="no")

        # Commnet: for 8.3, Lan routing displays Hair-pin
        # self.verifyTraffic(ips=["<redacted-ip>", "<redacted-ip>"], from_tunnel=self.tunnel_names[1][0], to_tunnel=self.tunnel_names[1][0], other_app="yes", lan_routing=self.ipsec_tunnelname)
        self.verifyTraffic(ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1487'))], from_tunnel=self.tunnel_names[1][0], to_tunnel=self.tunnel_names[1][0], other_app="yes")

        self.spsessions[0].execute("interface tunnel %s admin down" % self.tunnel_names[0][0])
        self.verifyPassThroughTraffic(ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1487'))], other_app="no")

    def verifyPassThroughTraffic(self, ips=[], other_app="yes", lan_routing=""):
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app=other_app)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if 'passthrough' in json_data["Tx Action"].lower() or 'passthrough_wan0' in json_data["Tx Action"].lower() or 'pass-through' in json_data["Tx Action"].lower():
                        find = True
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find, "There is no expected passthrough flow")

    def verifyTraffic(self, ips=[], from_tunnel="", to_tunnel="", other_app="yes", lan_routing=""):
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app=other_app)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Tx Action" in list(json_data.keys()) and from_tunnel in json_data["Tx Action"] and "WAN routing" in list(json_data.keys()) and to_tunnel in json_data["WAN routing"]:
                        if lan_routing != "":
                            assert_true(lan_routing in json_data["LAN routing"])
                        find = True
            if find:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find, "There is no expected flow")


    def verify_subnet(self):
        self.step.genStep(("ECVB learnt " + lab_credentials.get('ip_1486') + "/24"))
        find_subnet = 0
        for i in range(20):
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

        find_subnet = 0
        for i in range(10):
            find_subnet = 0
            output = self.spsessions[0].execute("show subnet bgp")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_1486') + "/24") in line and "LRN_SPS" in line and "BGP" in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 1:
                    break
            if find_subnet == 1:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 1, "Specific subnet is not learned via bgp")


    def config_Loopback_VR(self, vrsession, cmds = []):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    def configBGPVR(self, session, neighbor=None, asn=0, remote_asn=100):
        """
        auto6-vr2#show running-config | s bgp
        router bgp 300
         bgp log-neighbor-changes
         redistribute connected
         redistribute static
         neighbor <redacted-ip> remote-as 100
         neighbor <redacted-ip> update-source Loopback0
        """
        session.execute("configure terminal")
        session.execute("router bgp %d" % asn)
        session.execute("bgp log-neighbor-changes")
        session.execute("redistribute connected")
        # session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        session.execute("neighbor %s update-source loopback 0" % neighbor)  # use loopback to reach neighbor
        session.execute("end")
        session.execute("write")

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")
        session.execute("write")

    def tearDown_Case(self):
        try:
            self.tga["tgsess"].execute("killall ping")
            self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel_names[0][0])
            self.removeRouteMaps(self.sps[1])
            self.spsessions[1].execute(("no subnet " + lab_credentials.get('ip_2507') + "/32 segment Default nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            clearAllVRInfo(self.vrs)
            self.vrs = createSpecificVRInfo(["auto6-vr2"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
