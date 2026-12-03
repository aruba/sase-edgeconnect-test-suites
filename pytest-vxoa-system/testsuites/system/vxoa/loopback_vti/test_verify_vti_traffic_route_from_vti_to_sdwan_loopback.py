import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_traffic_route_from_vti_to_sdwan_loopback
]
class TestVerifyVTIVerifyVTITrafficRouteFromVTIToSDWANLoopback(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52946: VTI-36 Verify traffic routed from VTI interface to SD-WAN and vice-versa(VTI-32 page 105)
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.ipsec_tunnelname = "ipsec_" + genRandomChar("alphabet", 8)
        self.tgs_info = createSpecificTgInfos(['auto6-tga', 'auto6-tgb', "auto6-vr2tg"], params_match_rule='full')

    def test_verify_vti_traffic_route_from_vti_to_sdwan_loopback(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        """
        1.Create IPSEC Tunnel between VR2 and ECVB
        2.Configure VTI interface on ECVB
        interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel <ipsec_tunnel>
        3.Configure loopback interface on ECVB <redacted-ip>/32
        4.Configure loopback interface on VR2 <redacted-ip>/32
        5.Add route for loopback reachability through VTI/Tunnel on ECVB and VR2 respectively
        6.Configure BGP session between ECVB and VR2 anchored on loopbacks
        7.Configure SP tunnel between ECVA & ECVB
        8.Configure ECVB to allow BGP routes through SDWAN fabric to ECVA
        9.Configure ECVA to allow connected LAN/WAN subnet sharing
        10.Ping from TGA to VR2TG and TGB to VR2TG
        11.Ping from VR2TG to TGA and VR2TG to TGB
        """

        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4", "auto6-vr3"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]["vr_sess"])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]["vr_sess"])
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

        self.step.genStep("Configure loopback interface on ecvb")
        self.createLoopbackInterface(self.spsessions[1], interface_name='lo1', ip_address=(lab_credentials.get('ip_0013')), netmask=('255.255.255.255'))
        self.step.genStep(("Configure loopback0 interface with ip address " + lab_credentials.get('ip_2507') + " on VR2"))
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        self.step.genStep("Create ip route to loopback of ECVB on VR2")
        self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1"), ("no ip route " + lab_credentials.get('ip_1494') + " 255.255.255.0 Tunnel1")])
        self.step.genStep("Create ip route to loopback of VR2 on ECVB")
        json_data = {
            "prefix": {(lab_credentials.get('ip_1489') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1493')): {"interface": {"wan0": {"dir": "ANY", "metric": 50}}}}},
                       (lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                           (lab_credentials.get('ip_2886')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}
                       }}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure bgp with ecvb on vr2 via lo0")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_0013')), asn=100, remote_asn=100, via_loopback=False, from_interface="lo0")
        self.step.genStep("Configure bgp with vr2 on ecvb via lo1")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_0013')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=100, vti_interface="lo1")

        self.createTunnels(self.spsessions, [[(lab_credentials.get('ip_1517')), (lab_credentials.get('ip_1497'))]], "udp")
        self.step.genStep("Enable auto advertise local lan and wan subnets on ECVA")
        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")
        self.spsessions[0].execute("system auto-subnet segment 0 add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet segment 0 add-local-wan enable")

        self.step.genStep("Configure to allow bgp learnt route adv to SDWAN peer")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 match matchstr src_proto:bgp")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

        self.step.genStep(("Check BGP peer state, local IP lo1 interface IP " + lab_credentials.get('ip_0013')))
        num = 0
        for i in range(40):
            output = self.spsessions[1].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_0013')) in line and (lab_credentials.get('ip_2507')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbors not connected")

        self.step.genStep("Remove if there are any static routes for <redacted-ip>/24 and <redacted-ip>/24, "
                           "we will check if they are learnt through BGP")
        self.vrs[0]["vr_sess"].execute("conf t")
        self.vrs[0]["vr_sess"].execute(("no ip route " + lab_credentials.get('ip_1513') + " 255.255.255.0"))
        self.vrs[0]["vr_sess"].execute(("no ip route " + lab_credentials.get('ip_1515') + " 255.255.255.255"))
        self.vrs[0]["vr_sess"].execute(("no ip route " + lab_credentials.get('ip_1494') + " 255.255.255.0"))
        self.vrs[0]["vr_sess"].execute(("no ip route " + lab_credentials.get('ip_1496') + " 255.255.255.255"))
        self.vrs[0]["vr_sess"].execute("exit")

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
        time.sleep(2)
        self.spsessions[1].execute("active-flows reset-all")
        time.sleep(2)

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
        output = self.vrs[0]['vr_sess'].execute("sh ip route | inc B")
        lines = output.splitlines()
        found = 0
        for line in lines:
            if (lab_credentials.get('ip_0013')) in line and (lab_credentials.get('ip_1513') + "/24") in line:
                found = found + 1
            if (lab_credentials.get('ip_0013')) in line and (lab_credentials.get('ip_1494') + "/24") in line:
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
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.configVRRoute(self.vrs[0]['vr_sess'], routes=[("no ip route " + lab_credentials.get('ip_0013') + " 255.255.255.255 Tunnel1")])
            self.removeRouteMaps(self.sps[1])
            self.unconfigBGPAppliance(self.spsessions[1])
            self.spsessions[1].execute(("no bgp neighbor " + lab_credentials.get('ip_2507')))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteLoopbackInterface(self.spsessions[1], interface_name='lo1')
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            #clearAllVRInfo(self.vrs)
            #self.vrs = createSpecificVRInfo(["auto6-vr2"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

