import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_PortForwarding2PortILRMSpecialPort,
    pytest.mark.skip()
]
class TestPortForwarding2PortILRMSpecialPort(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-42180: Inbound Port Forwarding: Special ports like 4500, 500 should work
    author: ytan
    """
    def before(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0870'))
        self.sys_mode = getSystemMode(self.spsessions[2])
        self.skip_errors = True
        self.step.genStep("0. Change spb to inline mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[2], tgsession=self.tgs[0]['tgsess'], dest_mode="inline")
        session.waitForAppliancesToReboot([self.spsessions[2]])
        self.step.genStep("Wait 30 seconds to reboot %s" % self.sp_names[2])
        time.sleep(50)
        self.step.genStep("Regain appliance session")
        self.spsessions[2].close()
        self.spsessions[2] = ApplianceSession(self.sps[2])

        self.sys_mode = getSystemMode(self.spsessions[2])
        assert_true(self.sys_mode == 'router-inline', 'Switch to inline route failed')

        self.spsessions[2].execute("no cli session paging enable")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router' in x and ("lan1" in x or "wan1" in x)]
        for i in range(len(cmds)):
            self.spsessions[2].execute('no %s' % ' '.join(cmds[i].split()[:3]))

        self.configureTG()
        self.step.genInfo("Configure tg network done.")

        self.step.genInfo("Configure SSLVPN tunnel.")
        self.gmsrest = GmsRest()
        self.ol_name = "yotan_HA"
        self.step.genStep("Remove old overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.__restoreLabels()
        self.__config_NAT()
        self.__configOverlayManagerProperties()
        self.createOverlay()

    def __restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def createOverlay(self):
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "yotan_acl"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Add and apply Overlay with %s on GMS." % bonding_policy_map["2"])
        self.step.genStep(
            "Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (
                self.ol_name, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                                     "backup": []},
                        "bondingPolicy": 2,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"primary": [],
                                                             "backup": []}}}

        # appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # select_appliances = filter(lambda x: x['hostName'].endswith('B') or x['hostName'].endswith('A'), appliances)
        # nepks = map(lambda x: x['nePk'], select_appliances)

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        time.sleep(160)

        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)

    def __configOverlayManagerProperties(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec"
        manager_data['settings']['2']['mode'] = "ipsec"
        manager_data['settings']['3']['mode'] = "ipsec"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        self.step.genInfo(ret)


    def test_PortForwarding2PortILRMSpecialPort(self):
        self.before()

        self.port = 4500
        self.prot = "udp"
        self.step.genInfo("Set port to %d to test." % self.port)
        self.__testFlow()

        time.sleep(60)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=2)

        self.port = 500
        self.prot = "udp"
        self.step.genInfo("Change port to %d to test again." % self.port)
        self.__testFlow()

        time.sleep(60)

        self.step.genStep("Verify 3 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=2)

    def __testFlow(self):
        self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
        self.spsessions[2].execute("interface wan0 security-mode %d" % 2)
        self.spsessions[2].execute("no cli session paging enable")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr3' in x and "security-mode" in x]
        for i in range(len(cmds)):
            self.spsessions[2].execute('%s %d' % (' '.join(cmds[i].split()[:6]), 2))

        self.step.genStep("2. Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
        self.prot, self.port))
        self.spsessions[2].execute("interface wan0 security-mode %d" % 2)
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service"') % (self.port, self.prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')

        self.step.genStep("3. Configure the return path route")
        self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[2].execute(
            ("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP2_APPIP']))
        self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
        self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel)

        deleteRoutePolicies(self.spsessions[2])
        self.spsessions[2].execute(
            "route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot, self.port))
        self.spsessions[2].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)

        self.step.genStep("4. Start traffic from WanEm")
        self.sendTraffic(self.prot)

        self.step.genStep(
            "5. Verify that traffic reaches iperf %s server, Verify the information is correct in the flow details" % self.prot)
        assert_true(self.verifyFlows(ports=[str(self.port)],
                                     ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']],
                                     prot=self.prot, tunnel=self.pt_tunnel))
        self.verifyPTFlow()

    def __config_NAT(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']

        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        # a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'
        # if 'brifs' in b_deployment['modeIfs'][0]['applianceIPs'][0].keys():
        #     b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'
        # else:
        #     b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'

        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP1_WAN0_PUBLICIP']

        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = self.tb_para[
                'SP2_WAN0_PUBLICIP']
        else:
            b_deployment['modeIfs'][2]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP2_WAN0_PUBLICIP']

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)

    def tearDown_Case(self):
        self.spsessions[2].execute("no route-map map1 10")
        self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[2].execute("system dnat-rules delete")


