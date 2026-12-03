import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_portforwarding_2port_inline_ha_nat,
    pytest.mark.skip()
]
class TestPortForwarding2PortInlineHANAT(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-42181: Inbound Port Forwarding: Configured with HA and NAT IP should work
    author: ytan
    """
    def before(self):
        self.tg_names = ['offshore2-tga','offshore2-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.prot = ["udp"]
        self.pt_tunnel = 'test1_pt'
        self.port = [5000]
        self.server_ips = [self.tb_para['SP1_WAN0_PUBLICIP']]

        self.restoreInterfaces(self.spsessions, self.sps)

        self.tgs[0]['tgsess'].execute("killall iperf")
        self.tgs[0]['tgsess'].execute("ip route add %s via %s dev eth1" % (self.tb_para['WANEM1_ETH1_PUBLICIP'], self.tb_para['VRRP_LAN_IP']))
        self.step.genInfo("Configure tg network done.")

        self.step.genStep("0. Change spb to bridge mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[2], tgsession=self.tgs[1]['tgsess'], dest_mode="bridge")
        session.waitForAppliancesToReboot([self.spsessions[2]])
        self.step.genStep("Wait 80 seconds to reboot %s" % self.sp_names[2])
        time.sleep(80)
        self.step.genStep("Regain appliance session")
        self.spsessions[2].close()
        self.spsessions[2] = ApplianceSession(self.sps[2])

        self.sys_mode = getSystemMode(self.spsessions[2])
        assert_true(self.sys_mode == 'bridge', 'Switch to bridge failed')
        self.__configurePublic()

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x or 'system routing' in x or 'vrrp' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def __configurePublic(self):
        wan0_ips = [self.tb_para['SP1_APPIP'], self.tb_para['SP2_APPIP']]
        wan0_pips = [self.tb_para['SP1_WAN0_PUBLICIP'], self.tb_para['SP2_WAN0_PUBLICIP']]
        for i, app in enumerate([0, 2]):
            self.sys_mode = getSystemMode(self.spsessions[app])
            if self.sys_mode == 'router-inline':
                dev = 'wan0'
            elif self.sys_mode == 'bridge':
                dev = 'bvi0'
            configure_content = (
                '{\n'
                '"cache": {\n'
                '    "%s": {\n'
                '        "localIpAddress": "%s",\n'
                '        "publicIpAddress": "%s"\n'
                '            }\n'
                '        }\n'
                '}\n'
                % (dev, wan0_ips[i], wan0_pips[i])
            )
            applianceCliToShell(self.spsessions[app])
            self.spsessions[app].execute("echo '%s' > /var/opt/tms/.public_ips" % configure_content)
            applianceShellToCli(self.spsessions[app])

    def configHA(self):
        self.__configOverlayManagerProperties()
        self.step.genStep('Configure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne, {"overlaySettings": {"ipsecUdpPort": "12020"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne, {"overlaySettings": {"ipsecUdpPort": "12030"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne, {"overlaySettings": {"ipsecUdpPort": "12040"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        self.a_deployment = copy.deepcopy(a_deployment)
        self.c_deployment = copy.deepcopy(c_deployment)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'

        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP1_WAN0_PUBLICIP']

        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = self.tb_para[
                'SP2_WAN0_PUBLICIP']
        else:
            b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = self.tb_para['SP2_WAN0_PUBLICIP']

        # a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] ='auto'
        # if 'brifs' in b_deployment['modeIfs'][0]['applianceIPs'][0].keys():
        #     b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] ='auto'
        # else:
        #     b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'

        a_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxc1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxa1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 101}], "side": "lan"})

        #This requires related configuration on offshore2-fw1.
        a_deployment['modeIfs'][1]['applianceIPs'][0]["harden"] = 2

        c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-wan1-ip'], "mask": 30, "wanNexthop": self.tb_para['vxa1-lan1-ip'], "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
        c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan1", "applianceIPs": [
            {"ip": self.tb_para['vxc1-lan1-ip'], "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 100}], "side": "lan"})
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": self.a_ne, "haIf": "wan1"}, {"nePk": self.c_ne, "haIf": "wan1"}],
                  "subnet": self.tb_para['ha_subnet']}})

        time.sleep(20)
        self.step.genInfo("Modify label on deployment for HA deployment")

        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[0].execute("show running-config")
        interface = \
        [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[0].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
        self.spsessions[1].execute("no cli session paging enable")
        output = self.spsessions[1].execute("show running-config")
        interface = \
        [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan1 wan')][0].split()[2]
        self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)

    def configure_vrrp(self):
        self.step.genInfo("Modify vrrp to master on spc")
        self.spsessions[0].execute("interface lan0 vrrp 50 priority 130")
        self.spsessions[1].execute("interface lan0 vrrp 50 priority 120")
        time.sleep(10)
        self.spsessions[0].execute("show vrrp brief")

    def configure_port_forwarding(self):
        port_configuration = [
                              {
                                "srcSubnet": ("0.0.0.0/0"),
                                "destSubnet": "%s/32" % self.tb_para['SP1_APPIP'],
                                "destPort": "%s" % self.port[0],
                                "protocol": "%s" % self.prot[0],
                                "targetIp": "%s" % self.tb_para['TG1_DPIP'],
                                "targetPort": "%s" % self.port[0],
                                "comment": ""
                              }
                            ]
        if self.beyond819:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.a_ne, port_configuration)
        else:
            postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % self.a_ne, port_configuration)

    def test_portforwarding_2port_inline_ha_nat(self):
        self.before()
        self.configHA()
        deleteTunnel(self.spsessions)
        self.createOverlay()
        self.configure_vrrp()
        self.step.genStep(
            "2. Configure the Inbound Port Forwarding Rules to forward udp traffic to port on tga" )

        self.configure_port_forwarding()
        self.verify_tunnel_up()

        self.step.genStep(
            "Verify Inbound Port Forwarding Rules not using NAT IP address")
        ret = self.spsessions[0].execute('show system dnat-rules')
        port_line = [x for x in ret.splitlines() if "user" in x][0]
        assert_true(self.tb_para['SP1_WAN0_PUBLICIP'] not in port_line and str(self.port[0]) in port_line)

        self.step.genStep("3. Configure the return path route")
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[0].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP1_APPIP']))
        self.spsessions[0].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.pt_tunnel)

        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot[0], self.port[0]))
        self.spsessions[0].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)

        self.step.genStep("4. Start traffic from WanEm")
        self.sendTraffic()

        self.step.genStep("5. Verify that traffic reaches iperf udp/tcp server, Verify the information is correct in the flow details")
        assert_true(self.verifyFlows(ports=[str(self.port[0])],
                                     ips=[self.tb_para['WANEM1_ETH1_PUBLICIP'], self.tb_para['TG1_DPIP']],
                                     prot=self.prot[0], tunnel=self.pt_tunnel))
        self.verifyPTFlow()

    def sendTraffic(self):
        for i, prot in enumerate(self.prot):
            if prot == "udp":
                self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port[i])
                time.sleep(2)
                self.step.genInfo('on wanem1 run: nohup iperf -c %s -u -p %d -t 10 &' % (self.server_ips[i], self.port[i]))
                self.wanemsession.execute(
                    'nohup iperf -c %s -u -p %d -t 10 &' % (self.server_ips[i], self.port[i]))
                time.sleep(10)
                self.wanemsession.execute(
                    'nohup iperf -c %s -u -p %d -t 120 &' % (self.server_ips[i], self.port[i]))
            elif prot == "tcp":
                self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port[i])
                time.sleep(2)
                self.step.genInfo('on wanem1 run: nohup iperf -c %s -p %d -t 120 &' % (self.server_ips[i], self.port[i]))
                self.wanemsession.execute(
                    'nohup iperf -c %s -p %d -t 120 &' % (self.server_ips[i], self.port[i]))

    def verifyPTFlow(self):
        loop_times = 0
        self.step.genInfo("Check if via passthrough tunnel and NATed")
        for i, server_ip in enumerate([self.tb_para['SP1_APPIP']]):
            self.step.genInfo("Check %s with port %d" % (server_ip, self.port[i]))
            for loop_times in range(6):
                details = self.getFlowDetailRestWithSP(val=str(self.port[i]), sps = self.sps[0])
                """<redacted-ip>
                    NAT type:source-nat
                    NAT direction:outbound
                    NAT IP:<redacted-ip>
                    NAT Port:42228
                    Original Port:42228
                    NAT flow state:Forward NAT

                    Before:
                    NAT type:dest-nat
                    NAT direction:inbound
                    NAT IP:<redacted-ip>
                    NAT Port:5000
                    Original Port:5000
                    NAT flow state:Forward NAT
                """
                if len(details) > 0:
                    if self.beyond8200:
                        if "NAT" in details and "WAN DNAT" in details['NAT'] and 'NAT type' in details['NAT']['WAN DNAT']:
                            if details['NAT']['WAN DNAT']['NAT type'] == "dest-nat" and details['NAT']['WAN DNAT'][
                                'NAT IP'] == server_ip \
                                    and details['NAT']['WAN DNAT']['NAT Port'] == str(self.port[i]):
                                found = True
                                break
                        else:
                            time.sleep(2)
                    else:
                        if 'NAT' in list(details.keys()):
                            assert_true(details['NAT']['NAT']['NAT type'] in ["dest-nat", "source-nat"])
                            if details['NAT']['NAT']['NAT type'] == "dest-nat":
                                assert_equal(details['NAT']['NAT']['NAT Port'], str(self.port[i]))
                                assert_equal(details['NAT']['NAT']['NAT direction'], "inbound")
                            else:
                                assert_false(details['NAT']['NAT']['NAT Port'] == str(self.port[i]))
                                assert_equal(details['NAT']['NAT']['NAT direction'], "outbound")
                            assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                            if 'Original IP' in list(details['NAT']['NAT'].keys()):
                                assert_true(details['NAT']['NAT']['Original IP'] == server_ip)
                            if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                                assert_true(details['NAT']['NAT']['NAT IP'] == server_ip)
                            return
                        if 'NAT Info' in list(details.keys()):
                            assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                            assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port[i]))
                            assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                            if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                                assert_true(details['NAT Info']['NAT']['Original IP'] == server_ip)
                            if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                                assert_true(details['NAT Info']['NAT']['NAT IP'] == server_ip)
                            return
                        if 'NAT Info (Passthrough)' in list(details.keys()):
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port[i]))
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'],
                                         "Forward NAT")
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'],
                                         server_ip)
                            return
                        break
                else:
                    time.sleep(2)
            assert_true(loop_times < 5)

    def verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                pass
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        return True
            time.sleep(10)
        return False

    def __configOverlayManagerProperties(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                    "jitter": 0,
                    "autoMtu": True,
                    "dpdDelay": 300,
                    "udpFlows": 256,
                    "pfsgroup": "14",
                    "lifetime": 360,
                    "ipsecAntiReplayWindow": "1024",
                    "udpDestinationPort": 4163,
                    "ikeAuthenticationAlgorithm": "sha1",
                    "dpdRetry": 5,
                    "latency": 0,
                    "selectedFastfail": 1,
                    "autoMaxBandwidthEnabled": True,
                    "authenticationAlgorithm": "sha1",
                    "idStr": "",
                    "dhgroup": "14",
                    "fastfailWaitRtt": 5,
                    "lossVal": 0,
                    "dscp": "be",
                    "selectedFec": "disable",
                    "pfs": True,
                    "ikeEncryptionAlgorithm": "default",
                    "fecMinRatio": 0,
                    "idType": "address",
                    "lifebytes": 0,
                    "admin": "up",
                    "encryptionAlgorithm": "",
                    "fecMaxRatio": 10,
                    "mtu": 1600,
                    "exchangeMode": "main",
                    "mode": "ipsec_udp",
                    "ikeLifetime": 360,
                    "retryCount": 30,
                    "fastfailWaitBase": 150,
                    "reorderWait": 100
                }
            for i in range(1,4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        self.step.genInfo(ret)


    def tearDown_Case(self):
        self.spsessions[0].execute("no route-map map1 10")
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[0].execute("system dnat-rules delete")
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, self.a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, self.c_deployment)



