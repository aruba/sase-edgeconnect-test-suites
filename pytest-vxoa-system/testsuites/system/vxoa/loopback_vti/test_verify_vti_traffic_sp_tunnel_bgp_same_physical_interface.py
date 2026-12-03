import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_traffic_sp_tunnel_bgp_same_physical_interface
]
class TestVerifyVTIVerifyVTITrafficSPTunnelBGPSamePhysicalInterface(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52943: VTI-34 Verify SP tunnel and BGP over IPSEC on the same physical interface
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.ipsec_tunnelname = "ipsec_" + genRandomChar("alphabet", 8)
        self.tgs_info = createSpecificTgInfos(['auto6-tga', 'auto6-tgb', "auto6-vr2tg"], params_match_rule='full')

    def test_verify_vti_traffic_sp_tunnel_bgp_same_physical_interface(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        """
        1.Create IPSEC Tunnel on VR2 and ECVB
        2.Configure VTI interface on ECVB
        interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel <ipsec_tunnel>
        4.Configure BGP session between VTI0 ECVB and VR2
        5.Configure SP tunnel between ECVA & ECVB (using WAN0 interface)
        6.From TGA, ping VR2TG eth1 IP
        7.From TGB, ping VR2TG eth1 IP
        8.From VR2TG, ping TGA eth1 IP
        9.From VR2TG, ping TGB eth1 IP
        """
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr1", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR1")
        self.config_vr1(self.vrs[1]["vr_sess"])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]["vr_sess"])

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnelname)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnelname, vti_interface="vti0", interface_type="wan")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnelname)
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        # We should configure full match route for ipsec tunnel because bgp between vr2 and ecva will share subnet from 10.22.83.10. If not, it will break ipsec tunnel
        route_cli = ["conf t", ("no ip route " + lab_credentials.get('ip_1491') + " 255.255.255.0 " + lab_credentials.get('ip_1490')), ("ip route " + lab_credentials.get('ip_1492') + " 255.255.255.255 " + lab_credentials.get('ip_1490')), "end", "write"]
        self.configVRRoute(self.vrs[0]["vr_sess"], routes=route_cli)
        route_cli = ["conf t", ("ip route " + lab_credentials.get('ip_1492') + " 255.255.255.255 " + lab_credentials.get('ip_1484')), "end", "write"]
        self.configVRRoute(self.vrs[1]["vr_sess"], routes=route_cli)
        route_cli = ["conf t", ("ip route " + lab_credentials.get('ip_1511') + " 255.255.255.255 " + lab_credentials.get('ip_1489')), "end", "write"]
        self.configVRRoute(self.vrs[2]["vr_sess"], routes=route_cli)

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")

        self.step.genStep("Configure bgp with vr2 on ecvb via vti0")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2886')), remote_asn=100, vti_interface="vti0")
        """
        json_data = {"prefix": {"<redacted-ip>/32": {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            "<redacted-ip>": {"interface": {"wan0": {"dir": "ANY", "metric": 50}}}}}},
                     {"<redacted-ip>/32": {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                         "<redacted-ip>": {"interface": {"wan0": {"dir": "ANY", "metric": 50}}}}}}
                     }
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        """

        self.createTunnels(self.spsessions, [[(lab_credentials.get('ip_1511')), (lab_credentials.get('ip_1492'))]], "udp")

        self.step.genStep("Configure to allow bgp learnt route adv to SDWAN peer")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        num = 0
        for i in range(40):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_2886')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbors not connected")

        time.sleep(5)

        self.verify_subnet()
        self.verify_vr_learn_subnet()

        self.step.genStep("Check flows from tga to vr2tg and from tgb to vr2tg")
        self.tgs_info[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1487') + " &"))
        self.tgs_info[1]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1487') + " &"))
        time.sleep(2)
        self.verify_traffic()

        self.step.genStep("Check flows from vr2tg to tga and from vr2tg to tgb")
        self.tgs_info[0]["tgsess"].execute("killall ping")
        self.tgs_info[1]["tgsess"].execute("killall ping")
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(10)

        self.tgs_info[2]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1515') + " &"))
        self.tgs_info[2]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1496') + " &"))
        time.sleep(2)
        self.verify_traffic()

    def verify_traffic(self):
        find = 0
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1515'))], other_app="yes")
            self.step.genInfo("There are %d flows got" % len(flow_data))
            if len(flow_data) == 2:
                find = 0
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if 'auto6' in json_data["Tx Action"].lower() and 'auto6' in json_data["Rx Action"].lower():
                        find = find + 1
                    if self.ipsec_tunnelname in json_data["Tx Action"] and self.ipsec_tunnelname in json_data["Rx Action"]:
                        find = find + 1
            if find == 2:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find == 2, "There is no expected flows(tunnel, ipsec 3rd tunnel) for tga")

        find = 0
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1487')), (lab_credentials.get('ip_1496'))], other_app="yes")
            self.step.genInfo("There are %d flows got" % len(flow_data))
            if len(flow_data) > 0:
                find = 0
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if self.ipsec_tunnelname in json_data["Tx Action"] and self.ipsec_tunnelname in json_data[ "Rx Action"]:
                        find = find + 1
            if find == 1:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)
        assert_true(find == 1, "There is no expected flows(ipsec 3rd tunnel) for tgb")

    def verify_vr_learn_subnet(self):
        output = self.vrs[0]['vr_sess'].execute("show bgp *")
        lines = output.splitlines()
        found = 0
        for line in lines:
            if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_1513') + "/24") in line:
                found = found + 1
            if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_1494') + "/24") in line:
                found = found + 1
        assert_true(found == 2, "tga or tgb subnet is not learnt on vr2")


    def verify_subnet(self):
        self.step.genStep(("ECVB learnt " + lab_credentials.get('ip_1486') + "/24"))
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

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")

    def tearDown_Case(self):
        try:
            self.removeRouteMaps(self.sps[1])
            self.unconfigBGPAppliance(self.spsessions[1], nbr=(lab_credentials.get('ip_2886')))
            #self.spsessions[1].execute("no bgp neighbor <redacted-ip>")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            #clearAllVRInfo(self.vrs)
            #self.vrs = createSpecificVRInfo(["auto6-vr2"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

