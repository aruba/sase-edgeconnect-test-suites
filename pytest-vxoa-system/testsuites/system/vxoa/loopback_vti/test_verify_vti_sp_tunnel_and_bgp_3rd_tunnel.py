import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.loopback_vti_mini,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel
]
class TestVerifyVTIVerifySPTunnelBGP3rdTunnel(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52937: VTI-28 Verify SP tunnel (MPLS) and tunnel BGP-over-IPSEC (internet)
    author: ytan
    """
    def init(self):
        deleteTunnel(self.spsessions)
        self.ipsec_tunnelname = "ipsec_" + genRandomChar("alphabet", 8)
        self.tga = createSpecificTgInfos(['auto6-tga'], params_match_rule='full')[0]

    def test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        # Configure ipsec tunnel between ecvb-wan0 and vr2
        self.vrs = createSpecificVRInfo(["auto6-vr2", "auto6-vr4"])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[1]['vr_sess'])

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnelname)

        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnelname, vti_interface="vti0")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
       
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnelname)
        output = self.vrs[0]['vr_sess'].execute("show ip interface brief | i Tunnel")
        logging.info("show ip interface brief | i Tunnel")
        logging.info(output)
        output = self.vrs[0]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")
        logging.info("sh crypto ipsec sa interface tunnel1")
        logging.info(output)

        time.sleep(10)
        self.step.genInfo("Configure VR2 and ECVB with BGP configuration anchored on VTI")
        self.step.genStep("Configure bgp on vr2 to ecvb")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100, via_loopback=False, from_interface="Tunnel1")
        self.step.genStep("Configure bgp on ecvb to vr2 via vti0")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2886')), remote_asn=100, vti_interface="vti0")

        self.createTunnels(self.spsessions, [[(lab_credentials.get('ip_1517')), (lab_credentials.get('ip_1497'))]], "udp")

        self.step.genStep("Configure to allow bgp learnt route adv to SDWAN peer")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 match matchstr src_proto:bgp")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

        self.step.genStep(("Check BGP peer state, local IP vti interface IP " + lab_credentials.get('ip_2884')))
        num = 0
        for i in range(60):
            logging.info("Iteration: %s/60; Interval: 5 seconds" % i)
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

    def verify_subnet(self):
        self.step.genStep(("ECVB learnt " + lab_credentials.get('ip_1486') + "/24"))
        find_subnet = 0
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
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
                time.sleep(10)
        assert_true(find_subnet == 1, "Specific subnet is not learned via bgp")

        find_subnet = 0
        for i in range(50):
            logging.info("Iteration: %s/50; Interval: 5 seconds" % (i+1))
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
                time.sleep(10)
        assert_true(find_subnet == 1, "Specific subnet is not learned via bgp")


    def config_Loopback_VR(self, vrsession, cmds = []):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    if 0:
        def configBGPVR(self, session, neighbor=None, asn=0, remote_asn=100):
            """
            auto6-vr2#show running-config | s bgp
            router bgp 300
             bgp log-neighbor-changes
             redistribute connected
             redistribute static
             neighbor <redacted-ip> remote-as 100
             neighbor <redacted-ip> update-source Tunnel1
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
