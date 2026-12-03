import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_portforwarding_2port_inline_subinterface_vlan_ha_pat,
    pytest.mark.skip()
]
class TestPortForwarding2PortInlineSubInterfaceVlanHAPAT(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-41853: Inbound Port Forwarding: HA Mode on Both Sides
    author: ytan
    """
    def before(self):
        self.tg_names = ['offshore2-tga']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.wanemsession1 = createWanemCliSession(1)

        self.interfaces = ['wan1']
        self.prot = ["tcp", "udp"]
        self.pt_tunnel = 'test1_pt'
        self.pt_tunnel2 = 'test2_pt'
        self.port = [5000,8090] #vlan port, sub int port
        self.server_ips = [self.tb_para['SP1_WAN0_VLANIP_PUBLICIP'], self.tb_para['SP1_WAN0_SUBIP_PUBLICIP']]

        self.tgs[0]['tgsess'].execute("killall iperf")
        self.tgs[0]['tgsess'].execute("ip route add %s via %s dev eth1" % (self.tb_para['WANEM1_ETH1_PUBLICIP'], self.tb_para['VRRP_LAN_IP']))
        self.step.genInfo("Configure tg network done.")

    def configVLANAndSubinterface(self):
        self.step.genStep('Configure HA and SubInterface/VLAN')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne, {"overlaySettings": {"ipsecUdpPort": "12030"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne, {"overlaySettings": {"ipsecUdpPort": "12040"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        self.a_deployment = copy.deepcopy(a_deployment)
        self.c_deployment = copy.deepcopy(c_deployment)
        a_deployment['sysConfig']['haIf'] = 'wan1'
        c_deployment['sysConfig']['haIf'] = 'wan1'
        a_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] ='auto'
        if 'brifs' in list(b_deployment['modeIfs'][0]['applianceIPs'][0].keys()):
            b_deployment['modeIfs'][0]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] ='auto'
        else:
            b_deployment['modeIfs'][1]['applianceIPs'][0]["behindNAT"] = 'auto'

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
        a_deployment['modeIfs'][1]['applianceIPs'].append({"ip":self.tb_para['SP1_WAN0_VLANIP'],"mask":"24","vlan":100,"subif":None,"wanNexthop":self.tb_para['FW1_VLAN_IP'],"wanSide":True,"lanSide":False,"dhcp":False,"harden":2,"behindNAT":"none","label":"","maxBW":{"outbound":"2000"}})
        a_deployment['modeIfs'][1]['applianceIPs'].append({"ip":self.tb_para['SP1_WAN0_SUBIP'],"mask":"24","subif":None,"wanNexthop":self.tb_para['WANEM_DPIP1'],"wanSide":True,"lanSide":False,"dhcp":False,"harden":2,"behindNAT":"none","label":"","maxBW":{"outbound":"2000"}})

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

    def test_portforwarding_2port_inline_subinterface_vlan_ha_pat(self):
        self.before()
        self.configVLANAndSubinterface()
        self.configure_vrrp()

        self.step.genStep("2. Configure the Inbound Port Forwarding Rules to forward %s/%s traffic to port %d/%d on tgb" % (self.prot[0],self.prot[1], self.port[0], self.port[1]))

        self.spsessions[0].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service|0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service"') % (
                                    self.port[0], self.prot[0], self.tb_para['TG1_DPIP'], self.port[0],
                                    self.port[1], self.prot[1], self.tb_para['TG1_DPIP'], self.port[1]))
        self.spsessions[0].execute('show system dnat-rules')

        self.step.genStep("3. Configure the return path route")
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel2)
        self.spsessions[0].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP1_WAN0_VLANIP']))
        self.spsessions[0].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel2, self.tb_para['SP1_WAN0_SUBIP']))
        self.spsessions[0].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.pt_tunnel)
        self.spsessions[0].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel2)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.pt_tunnel2)

        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot[0], self.port[0]))
        self.spsessions[0].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)

        self.spsessions[0].execute("route-map map1 20 match matchstr protocol:%s,either_port:%d" % (self.prot[1], self.port[1]))
        self.spsessions[0].execute('route-map map1 20 set tunnel %s if-down pass-through' % self.pt_tunnel2)

        self.step.genStep("4. Start traffic from WanEm")
        self.sendTraffic()

        self.step.genStep("5. Verify that traffic reaches iperf udp/tcp server, Verify the information is correct in the flow details")
        assert_true(self.verifyFlows(ports=[str(self.port[0])],
                                     ips=[self.tb_para['WANEM1_ETH1_PUBLICIP'], self.tb_para['TG1_DPIP']],
                                     prot=self.prot[0], tunnel=self.pt_tunnel))
        assert_true(self.verifyFlows(ports=[str(self.port[1])],
                                     ips=[self.tb_para['WANEM1_ETH1_PUBLICIP'], self.tb_para['TG1_DPIP']],
                                     prot=self.prot[1], tunnel=self.pt_tunnel2))
        self.verifyPTFlow()

        self.after()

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
        for i, server_ip in enumerate([self.tb_para['SP1_WAN0_VLANIP'], self.tb_para['SP1_WAN0_SUBIP']]):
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
                        if 'NAT Info' in list(details.keys()):
                            assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                            assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port[i]))
                            assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                            if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                                assert_true(details['NAT Info']['NAT']['Original IP'] == server_ip)
                            if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                                assert_true(details['NAT Info']['NAT']['NAT IP'] == server_ip)
                        if 'NAT Info (Passthrough)' in list(details.keys()):
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port[i]))
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'],
                                         "Forward NAT")
                            assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'],
                                         server_ip)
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

    def tearDown_Case(self):
        self.spsessions[0].execute("no route-map map1 10")
        self.spsessions[0].execute("no route-map map1 20")
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[0].execute("no interface tunnel %s" % self.pt_tunnel2)
        self.spsessions[0].execute("system dnat-rules delete")
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, self.a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, self.c_deployment)



