import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gms_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.loopback_vti,
    pytest.mark.vti,
    pytest.mark.test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel_subnet_disable
]
class TestVerifyVTIVerifySPTunnelBGP3rdTunnelSubnetDisable(SystemVxoaLoopbackVTITemp, TestCase):
    """
    VXOA-52939: VTI-30 Verify SP tunnel (MPLS) and tunnel BGP-over-IPSEC (internet) - subnet sharing disabled
    author: ytan
    """
    def init(self):
        self.restoreLabels()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        self.createOverlay()
        self.ipsec_tunnelname = "bgp_ipsec"
        self.tga = createSpecificTgInfos(['auto6-tga'], params_match_rule='full')[0]
        self.spsession_shell = ApplianceSession(self.sps[1])
        applianceCliToShell(self.spsession_shell)

    def test_verify_vti_sp_tunnel_and_bgp_3rd_tunnel_subnet_disable(self):
        self.systemLoopbackVTITemp()

    def systemLoopbackVTITemp(self):
        """
        Steps: Refer: VXOA-48381
        1. Create bgp with vti on ecvb and vr2
        2. Create bgp on ecva and vr2
        3. Create overlay through wan1 between ecva and ecvb, set best route
        4. Ping from tga to tgb, flow traffic goes through sp tunnel if subnet sharing enabled
        5. Disable subnet sharing, traffic should go through bgp route
        """

        self.vrs = createSpecificVRInfo(["auto6-vr1", "auto6-vr2", "auto6-vr3", "auto6-vr4"])
        self.step.genStep("Configure VR1")
        self.config_vr1(self.vrs[0]['vr_sess'])
        self.step.genStep("Configure VR2")
        self.config_vr2(self.vrs[1]['vr_sess'])
        self.step.genStep("Configure VR3")
        self.config_vr3(self.vrs[2]['vr_sess'])
        self.step.genStep("Configure VR4")
        self.config_vr4(self.vrs[3]['vr_sess'])

        route_cli = ["conf t", ("no ip route " + lab_credentials.get('ip_1491') + " 255.255.255.0 " + lab_credentials.get('ip_1490')), ("ip route " + lab_credentials.get('ip_1492') + " 255.255.255.255 " + lab_credentials.get('ip_1490')),
                     ("ip route " + lab_credentials.get('ip_1511') + " 255.255.255.255 " + lab_credentials.get('ip_1485'))]
        self.configVRRoute(self.vrs[1]["vr_sess"], routes=route_cli)

        self.step.genStep("Configure VTI interfaces")
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname, s_ip=(lab_credentials.get('ip_1492')), d_ip=(lab_credentials.get('ip_1489')), key="ecorg")
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_tunnelname)

        self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
        self.createVTIInterfaceCLI(self.spsessions[1], local_ip=(lab_credentials.get('ip_2884')), ipsec_tunnel=self.ipsec_tunnelname, vti_interface="vti0")
        self.step.genStep("Check show interfaces commands on CLI")
        time.sleep(10)
        self.verifyVTIInterface(self.spsessions[1], vti_interface="vti0", ip_address=(lab_credentials.get('ip_2884')))
        self.spsessions[1].execute(("ping " + lab_credentials.get('ip_2886') + " -c 5"), timeout=10)
        time.sleep(10)
        val = self.before

        self.spsessions[1].execute("show tunnel %s ipsec sas" % self.ipsec_tunnelname)
        self.vrs[1]['vr_sess'].execute("show ip interface brief | i Tunnel")
        self.vrs[1]['vr_sess'].execute("sh crypto ipsec sa interface tunnel1")

        self.spsessions[1].execute(("subnet " + lab_credentials.get('ip_2507') + "/32 segment Default nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))

        self.step.genStep(("Configure loopback with " + lab_credentials.get('ip_2507') + "/24 on vr2"))
        loopback_cli = ["conf t", "interface Loopback0", ("ip address " + lab_credentials.get('ip_2507') + " 255.255.255.0"), "end"]
        self.config_Loopback_VR(self.vrs[1]["vr_sess"], cmds=loopback_cli)
        #We should configure full match route for ipsec tunnel because bgp between vr2 and ecva will share subnet from 10.22.83.10. If not, it will break ipsec tunnel

        json_data = {"prefix": {
            (lab_credentials.get('ip_1484') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                (lab_credentials.get('ip_1512')): {"interface": {"wan0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[0])

        json_data = {"prefix": {(lab_credentials.get('ip_2507') + "/32"): {"advert": False, "advert_bgp": False, "advert_ospf": False, "nhop": {
                                    (lab_credentials.get('ip_2886')): {"interface": {"vti0": {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
        time.sleep(10)

        self.configBGPVR_Common(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_1511')), asn=100, remote_asn=200)
        self.configBGPVR(self.vrs[1]['vr_sess'], neighbor=(lab_credentials.get('ip_2884')), asn=100, remote_asn=100)
        #self.configVRRoute(self.vrs[1]['vr_sess'], routes=["ip route <redacted-ip> 255.255.255.255 Tunnel1"])

        self.step.genStep("Configure bgp with vr2 on ecva via wan0")
        self.enableBGPAppliance(self.spsessions[0], router_id=(lab_credentials.get('ip_1511')), asn=200)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[0], neighbor=(lab_credentials.get('ip_1484')), remote_asn=100, vti_interface="wan0", adjacency="multi-hop")

        self.step.genStep("Configure bgp with vr2 on ecvb via vti0")
        self.enableBGPAppliance(self.spsessions[1], router_id=(lab_credentials.get('ip_2884')), asn=100)
        time.sleep(10)
        self.configNeighbourAppliance(self.spsessions[1], neighbor=(lab_credentials.get('ip_2507')), remote_asn=100, vti_interface="vti0")

        #self.step.genStep("Configure to allow bgp learnt route adv to SDWAN peer")
        #self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 match matchstr src_proto:bgp")
        #self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

        self.step.genStep("Check BGP peer state on ecva")
        num = 0
        for i in range(60):
            output = self.spsessions[0].execute("show bgp neighbors")
            num = 0
            if "Established" in output:
                lines = output.splitlines()
                for line in lines:
                    if (lab_credentials.get('ip_1511')) in line and (lab_credentials.get('ip_1484')) in line and "Established" in line:
                        num = 1
                        break
            if num == 1:
                break
            else:
                time.sleep(5)
        assert_true(num == 1, "Neighbors not connected")

        self.step.genStep(("Check BGP peer state on ecvb, local IP is vti interface IP " + lab_credentials.get('ip_2884')))
        num = 0
        for i in range(60):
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

        self.verify_flow()

    def configBGPVR_Common(self, session, neighbor=None, asn=100, remote_asn=100):
        session.execute("configure terminal")
        session.execute("no router bgp 50")
        session.execute("no router bgp 100")
        session.execute("router bgp %d" % asn)
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        session.execute("neighbor %s update-source gigabitEthernet 1" % neighbor)
        session.execute("neighbor %s ebgp-multihop 3" % neighbor)
        session.execute("end")

    def verify_flow(self):
        self.spsessions[0].execute("show subnet learned")
        self.step.genStep("Enable subnet sharing on ecvb, flow should go through SP tunnel")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65505 match matchstr src_proto:local")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65505 set setstr action:permit")
        self.spsessions[0].execute("show subnet learned")
        time.sleep(30)
        self.spsessions[0].execute("show subnet learned")
        time.sleep(30)
        self.spsessions[0].execute("show subnet learned")
        time.sleep(30)
        self.spsessions[0].execute("show subnet learned")
        #output = self.spsession_shell.execute("sc show running-config full | grep default_rtmap_to_subsh | grep src_proto:local")
        #self.cmd_deny = " ".join(output.split()[:3]) + " set setstr action:deny"
        #self.cmd_permit = " ".join(output.split()[:3]) + " set setstr action:permit"
        #self.step.genInfo("Run command '%s'" % self.cmd_permit)
        #self.spsessions[1].execute(self.cmd_permit)

        self.tga["tgsess"].execute("killall ping")
        self.spsessions[0].execute("active-flows reset-all")
        self.spsessions[1].execute("active-flows reset-all")
        self.tga["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1496') + " &"))

        self.verifyTraffic(ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1496'))], from_tunnel="to_auto6-ecvb_yotan_ol", other_app="no")

        self.step.genStep("Disable subnet sharing on ecvb, flow should go through passthrough tunnel")
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65505 set setstr action:deny")
        #self.step.genInfo("Run command '%s'" % self.cmd_deny)
        #self.spsessions[1].execute(self.cmd_deny)

        self.spsessions[0].execute("active-flows reset-all")

        self.verify_subnet_not_learned()   # subnet not learnt through SDWAN
        self.verify_subnet_learned()       # subnet learnt through bgp

        self.verifyTraffic(ips=[(lab_credentials.get('ip_1515')), (lab_credentials.get('ip_1496'))], from_tunnel="Passthrough_MPLS_yotan_ol", other_app="no")
        self.tga["tgsess"].execute("killall ping")

    def verifyTraffic(self, ips=[], from_tunnel="", other_app="no"):
        time.sleep(2)
        find = False
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=ips, other_app=other_app)
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Tx Action" in list(json_data.keys()) and from_tunnel in json_data["Tx Action"]:
                        find = True
            if find:
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(find, "There is no expected flow")


    def verify_subnet_learned(self):
        self.step.genStep(("ECVA learnt " + lab_credentials.get('ip_1494') + "/24"))
        find_subnet = 0
        for i in range(50):
            find_subnet = 0
            output = self.spsessions[0].execute("show subnet bgp")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_1494') + "/24") in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 1:
                    break
            if find_subnet == 1:
                break
            else:
                time.sleep(5)
        assert_true(find_subnet == 1, "Specific subnet is not learned on ecva via bgp")

    def verify_subnet_not_learned(self):
        find_subnet = 0
        for i in range(50):
            find_subnet = 0
            output = self.spsessions[0].execute("show subnet learned")
            lines = output.splitlines()
            for line in lines:
                if (lab_credentials.get('ip_1494') + "/24") in line:
                    find_subnet = find_subnet + 1
                if find_subnet == 1:
                    break
            if find_subnet == 1:
                break
            else:
                time.sleep(2)
        assert_true(find_subnet == 0, "Specific subnet is learned on ecva via sdwan")

    def config_Loopback_VR(self, vrsession, cmds=[]):
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        for x in cmds:
            vrsession.execute(x)

    def createOverlay(self):
        self.ol_name = "yotan_ol"
        self.acl_name = "yotan_acl"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": ["2"], "backup": []},
                        "bondingPolicy": 2,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay","local_breakout"],
                                           "localBreakout": {"backup": [], "primary": ["1"]}}}
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def configBGPVR(self, session, neighbor=None, asn=0, remote_asn=100):
        session.execute("configure terminal")
        session.execute("no router bgp 50")
        session.execute("router bgp %d" % asn)
        # session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        session.execute("neighbor %s update-source loopback 0" % neighbor)  # use loopback to reach neighbor
        session.execute("end")

    def configVRRoute(self, session, routes=[]):
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance
        session.execute("end")

    def tearDown_Case(self):
        try:
            self.tga["tgsess"].execute("killall ping")
            self.removeRouteMaps(self.sps[1])
            self.spsessions[1].execute(("no subnet " + lab_credentials.get('ip_2507') + "/32 segment Default nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))
            self.spsessions[1].execute(("no subnet " + lab_credentials.get('ip_2507') + "/32 nexthop " + lab_credentials.get('ip_1493') + " interface vti0"))
            self.unconfigBGPAppliance(self.spsessions[1])
            #self.spsessions[1].execute(self.cmd_permit)
            self.spsessions[1].execute("rtmap default_rtmap_to_subsh 65505 set setstr action:permit")
            self.deleteVTIInterfaceCLI(self.spsessions[1], vti_interface="vti0")
            self.deleteIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_tunnelname)
            #clearAllVRInfo(self.vrs)
            #self.vrs = createSpecificVRInfo(["auto6-vr2"])
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=100)
            self.unconfigBGPVR(self.vrs[1]['vr_sess'], asn=50)
            self.unconfig_Loopback_VR(self.vrs[1]['vr_sess'])
            json_data = {}
            appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, json_data, self.sps[1])
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.spsession_shell.close()
            self.step.genInfo("All completed.")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
