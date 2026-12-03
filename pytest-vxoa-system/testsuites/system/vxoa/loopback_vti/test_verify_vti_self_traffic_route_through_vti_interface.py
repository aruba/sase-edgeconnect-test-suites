import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_self_traffic_route_through_vti_interface
]
class TestVerifyVTIVerifyVTISelfTrafficRouteThroughVTIInterface(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52942: VTI-33 Verify self traffic routed through VTI interface
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.ipsec_tunnelname = "ipsec_" + genRandomChar("alphabet", 8)
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_vti_self_traffic_route_through_vti_interface(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan0 and vr2
        """
        1.Create IPSEC Tunnel between VR2 and ECVB
        2.Configure VTI interfaces on ECVB
        interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel <self.ipsec_tunnelname>
        3.Configure BGP session between VTI0 ECVB and VR2
        4.Ping vr2tg-eth1 with source as ecvb-wan0-ip
        5.Verify flow
        """

        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr3"])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])

        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])

        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[1]['vr_sess'])

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        time.sleep(40)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnelname)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnelname, vti_interface="vti0", interface_type="wan")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))

        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel bgp_ipsec ipsec sas")
        self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")

        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=200, remote_asn=100, via_loopback=False, from_interface="Tunnel1")

        #self.configVRRoute(self.vrs[0]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1", ""])

        self.step.genStep("Configure bgp with vr2 on ecvb via vti0")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)

        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2886')), remote_asn=200, vti_interface="vti0")

        time.sleep(30)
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

        self.verify_subnet()

        self.verify_vr_learn_subnet()

        self.step.genStep("Check flows from wan0 of ecvb to vr2tg")
        self.spsession_shell.execute("nohup ping %s -I %s &" % (self.tb_para["vr2tg-eth1"], self.tb_para["ecvb-wan0-ip"]), timeout=2)

        self.verify_traffic()

        self.spsession_shell.execute('killall ping')

    def verify_traffic(self):
        find = 0
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["vr2tg-eth1"], self.tb_para["ecvb-wan0-ip"]], other_app="yes")
            self.step.genInfo("There are %d flows got" % len(flow_data))
            if len(flow_data) == 1:
                find = 0
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    # Changing pass-through to Passthrough as o/p is diff in <redacted-ip> onwards
                    if self.ipsec_tunnelname in json_data["Tx Action"] and ("Passthrough" in
                                                                            json_data["Rx Action"] or self.ipsec_tunnelname in json_data["Rx Action"]):
                        find = find + 1

                    if self.ipsec_tunnelname in json_data["Tx Action"] and ("pass-through" in
                                                                            json_data["Rx Action"] or self.ipsec_tunnelname in json_data["Rx Action"]):
                        find = find + 1
            if find == 1:
                break
            else:
                time.sleep(10)
        assert_true(find == 1, "There is no expected flow on ecvb")

    def verify_vr_learn_subnet(self):
        output = self.vrs[0]['vr_sess'].execute("show bgp *")
        lines = output.splitlines()
        found = 0
        for line in lines:
            if (lab_credentials.get('ip_2884')) in line and (lab_credentials.get('ip_1491') + "/24") in line:
                found = found + 1
        assert_true(found == 1, "wan0 subnet is not learnt on vr2")

    def verify_subnet(self):
        self.step.genStep(("Verify ECVB learnt " + lab_credentials.get('ip_1486') + "/24"))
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

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance

        session.execute("end")

    def tearDown_Case(self):
        try:
            self.spsession_shell.execute('killall ping')
            self.spsession_shell.close()
            self.removeRouteMaps(self.sps[1])
            self.unconfigBGPAppliance(self.spsessions[1])
            self.spsessions[1].execute(("no bgp neighbor " + lab_credentials.get('ip_1489')))
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            clearAllVRInfo(self.vrs)
            self.vrs = createSpecificVRInfo(["auto6-vr2"])
            self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=200)
            self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

