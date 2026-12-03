import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_portforwarding_4port_ilrm_subinterface_vlan,
    pytest.mark.skip()
]
class TestPortForwarding4PortILRMSubInterfaceVlan(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-41011: Inbound Port Forwarding: Inline Router Mode: With Different Interfaces and several rules
    author: ytan
    """
    def before(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0882'))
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
        self.wanemsession1 = createWanemCliSession(1)

        self.configureTG()
        self.step.genInfo("Configure tg network done.")
        self.interfaces = ['wan1']
        self.prot = ["tcp", "udp"]
        self.pt_tunnel = 'test1_pt'
        self.pt_tunnel2 = 'test2_pt'
        self.port = [5000,8090] #vlan port, sub int port
        self.server_ips = [self.tb_para['SP2_WAN1_SUBIP'], self.tb_para['SP2_WAN1_VLANIP']]

        self.tgs[0]['tgsess'].execute("ifdown eth2.%s" % self.tb_para["WANEM2_ETH2_VLANID"])
        self.tgs[0]['tgsess'].execute("ip route add %s via %s dev eth2" % (self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['SP2_WAN1_IP']))
        self.step.genInfo("Configure tg network done.")

    def configSubinterface(self, security_mode):
        self.step.genInfo("Configure sp2 wan1 sub interface.")
        cmds = ["system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.tb_para["SP2_WAN1_SUBIP"], self.tb_para["WANEM2_DPIP2"]),
                "system router rtr4 ip %s outbound-max-bw 2000" % self.tb_para["SP2_WAN1_SUBIP"],
                "system router rtr4 ip %s security-mode %d" % (self.tb_para["SP2_WAN1_SUBIP"], security_mode)]
        for cmd in cmds:
            self.spsessions[2].execute(cmd)

        self.spsessions[2].execute("wr m")

    def configVLAN(self, security_mode):
        self.step.genInfo("Configure sp2 wan1 vlan.")
        cmds = ["system router rtr4 ip %s /24 nexthop %s vlan %s" % (self.tb_para["SP2_WAN1_VLANIP"], self.tb_para["WANEM2_ETH2_VLANIP"], self.tb_para["WANEM2_ETH2_VLANID"]),
                "system router rtr4 ip %s outbound-max-bw 2000" % self.tb_para["SP2_WAN1_VLANIP"],
                "system router rtr4 ip %s security-mode %d" % (self.tb_para["SP2_WAN1_VLANIP"], security_mode)]
        for cmd in cmds:
            self.spsessions[2].execute(cmd)

        self.spsessions[2].execute("wr m")

    def test_portforwarding_4port_ilrm_subinterface_vlan(self):
        self.before()

        for mode in [2]:
            for interface in self.interfaces:
                self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
                self.spsessions[2].execute("no cli session paging enable")
                cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr4' in x and "security-mode" in x]
                for i in range(len(cmds)):
                    self.spsessions[2].execute('%s %d' % (' '.join(cmds[i].split()[:6]), mode))

                self.configSubinterface(mode)
                self.configVLAN(mode)

                self.step.genStep("2. Configure the Inbound Port Forwarding Rules to forward %s/%s traffic to port %d/%d on tgb" % (self.prot[0],self.prot[1], self.port[0], self.port[1]))
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))

            self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service|0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service"') % (
                                        self.port[0], self.prot[0], self.tb_para['TG2_DPIP'], self.port[0],
                                        self.port[1], self.prot[1], self.tb_para['TG2_DPIP'], self.port[1]))
            self.spsessions[2].execute('show system dnat-rules')

            self.step.genStep("3. Configure the return path route")
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel2)
            self.spsessions[2].execute("wr m")
            time.sleep(20)
            self.spsessions[2].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP2_WAN1_VLANIP']))
            self.spsessions[2].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel2, self.tb_para['SP2_WAN1_SUBIP']))
            self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
            self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel)
            self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel2)
            self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel2)

            deleteRoutePolicies(self.spsessions[2])
            self.spsessions[2].execute("route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot[0], self.port[0]))
            self.spsessions[2].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)

            self.spsessions[2].execute("route-map map1 20 match matchstr protocol:%s,either_port:%d" % (self.prot[1], self.port[1]))
            self.spsessions[2].execute('route-map map1 20 set tunnel %s if-down pass-through' % self.pt_tunnel2)

            self.step.genStep("4. Start traffic from WanEm")
            self.sendTraffic()

            self.step.genStep("5. Verify that traffic reaches iperf udp/tcp server, Verify the information is correct in the flow details")
            assert_true(self.verifyFlows(ports=[str(self.port[0])],
                                         ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG2_DPIP']],
                                         prot=self.prot[0], tunnel=self.pt_tunnel))
            assert_true(self.verifyFlows(ports=[str(self.port[1])],
                                         ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                                         prot=self.prot[1], tunnel=self.pt_tunnel2))
            self.verifyPTFlow()

        self.after()

    def sendTraffic(self):
        for i, prot in enumerate(self.prot):
            if prot == "udp":
                self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port[i])
                time.sleep(2)
                self.step.genInfo('on wanem1 run: nohup iperf -c %s -u -p %d -t 10 &' % (self.server_ips[i], self.port[i]))
                self.wanemsession1.execute(
                    'nohup iperf -c %s -u -p %d -t 10 &' % (self.server_ips[i], self.port[i]))
                time.sleep(10)
                self.wanemsession1.execute(
                    'nohup iperf -c %s -u -p %d -t 120 &' % (self.server_ips[i], self.port[i]))
            elif prot == "tcp":
                self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port[i])
                time.sleep(2)
                self.step.genInfo('on wanem1 run: nohup iperf -c %s -p %d -t 120 &' % (self.server_ips[i], self.port[i]))
                self.wanemsession1.execute(
                    'nohup iperf -c %s -p %d -t 120 &' % (self.server_ips[i], self.port[i]))

    def verifyPTFlow(self):
        loop_times = 0
        self.step.genInfo("Check if via passthrough tunnel and NATed")
        for i, server_ip in enumerate(self.server_ips):
            self.step.genInfo("Check %s with port %d" % (server_ip, self.port[i]))
            for loop_times in range(6):
                details = self.getFlowDetailRest(val=str(self.port[i]), other_app='yes')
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
                        if "NAT" in details and "WAN DNAT" in details['NAT'] and 'NAT type' in details['NAT'][
                            'WAN DNAT']:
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
                                if 'Original IP' in list(details['NAT']['NAT'].keys()):
                                    assert_true(details['NAT']['NAT']['Original IP'] == server_ip)
                                if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                                    assert_true(details['NAT']['NAT']['NAT IP'] == server_ip)
                            else:
                                assert_false(details['NAT']['NAT']['NAT Port'] == str(self.port[i]))
                                assert_equal(details['NAT']['NAT']['NAT direction'], "outbound")
                                if 'Original IP' in list(details['NAT']['NAT'].keys()):
                                    assert_true(details['NAT']['NAT']['Original IP'] != server_ip)
                                if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                                    assert_true(details['NAT']['NAT']['NAT IP'] != server_ip)
                            assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")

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



