import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_verify_traffic_to_lan_vice_versa
]
class TestVerifyVTIVerifyTrafficToLanViceVersa(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52932: VTI-21 Verify traffic routed from VTI interface to LAN and vice-versa
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.tga = createSpecificTgInfos(['auto6-tga'], params_match_rule='full')[0]

    def test_verify_vti_verify_traffic_to_lan_vice_versa(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecva and vr2
        # Configure ipsec tunnel between ecvb and vr2
        # Delete tunnel between ecva and ecvb

        self.vrs = createSpecificVRInfo(["auto6-vr1", "auto6-vr2", "auto6-vr3"])
        self.step.genStep("Configure VR1")
        self.config_vr1(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[1]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]['vr_sess'])

        self.step.genStep("Configure ipsec tunnels")
        self.configVRRoute(self.vrs[1]['vr_sess'], routes=[("ip route " + lab_credentials.get('ip_1492') + " 255.255.255.255 " + lab_credentials.get('ip_1490')), ("ip route " + lab_credentials.get('ip_1511') + " 255.255.255.255 " + lab_credentials.get('ip_1485'))])
        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1511')), d_ip=(lab_credentials.get('ip_1484')), key="ecorg0")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec", s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(120)
        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel="bgp_ipsec")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel="bgp_ipsec")

        self.step.genStep("Configure VTI interfaces")
        self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti0")
        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=(lab_credentials.get('ip_2954')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel="bgp_ipsec", vti_interface="vti0")

        self.spsessions[0].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel0")

        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(5)
        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2954')))
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[0].execute(("ping " + lab_credentials.get('ip_2955') + " -c 5"), timeout=10)
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        json_data = {"prefix": {(lab_credentials.get('ip_1494') + "/24"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_2955')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])

        json_data = {"prefix": {(lab_credentials.get('ip_1513') + "/24"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
            (lab_credentials.get('ip_2886')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2954')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel0")
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1", append=True)

        #Don't need following routes as tunnel on VRs and VTI on appliances are made to be in same subnet; And tga and tgb subnets are learnt through BGP
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", "ip route <redacted-ip> 255.255.255.0 Tunnel1", "ip route <redacted-ip> 255.255.255.255 Tunnel0", "ip route <redacted-ip> 255.255.255.0 Tunnel0"])

        self.configBGPAppliance(self.spsessions[0], router_id=(lab_credentials.get('ip_2954')), neighbor=(lab_credentials.get('ip_2955')), asn=100, remote_asn=100, vti_interface="vti0")
        self.configBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), neighbor=(lab_credentials.get('ip_2886')), asn=100, remote_asn=100, vti_interface="vti0")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        for i in range(30):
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

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2954')))
        for i in range(30):
            output = self.spsessions[0].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_2954')) in line and (lab_credentials.get('ip_2955')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbors not connected")

        self.step.genStep("Send traffic between Tga and Tgb and check traffic")
        self.verifyTraffic(is_pass=True)

    def verifyTraffic(self, is_pass=True):
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")
        self.tga["tgsess"].execute("killall ping")
        self.tga["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1496') + " &"))
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1496'))], other_app="yes")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and 'bgp_ipsec' in json_data["Rx Action"]:
                        find = True
                        break
            if find or is_pass == False:
                break
            else:
                self.spsessions[1].execute("show active-flows")
                time.sleep(10)

        assert_true(find)

        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1496'))], other_app="no")
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and 'bgp_ipsec' in json_data["Rx Action"]:
                        find = True
                        break
            if find:
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(find)

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)

        session.execute("end")
        session.execute("write")

    def tearDown_Case(self):
        try:
            self.tga["tgsess"].execute("killall ping")
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=100)
            self.unconfigBGPAppliance(self.spsessions[0])
            self.unconfigBGPAppliance(self.spsessions[1])
            self.deleteVTIInterfaceCLI(self.spsessions[0], vti_interface="vti0")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[0], tunnel_name="bgp_ipsec")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name="bgp_ipsec")
            #self.unconfig_Loopback_VR(self.vrs[1]['vr_sess'])
            list(map(lambda x: x.close(), self.spsessions))
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

