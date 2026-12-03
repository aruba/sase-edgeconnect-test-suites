import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_PortForwarding4PortILRMTCP,
    pytest.mark.skip()
]
class TestPortForwarding4PortILRMTCP(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-39877: Inbound Port Forwarding: 4 Port Inline Router Mode: TCP Traffic
    author: ytan
    """
    def before(self):
        self.tb_para['TG2_DPIP'] = (lab_credentials.get('ip_0870'))
        self.tb_para['TG4_DPIP'] = (lab_credentials.get('ip_0882'))
        self.port = 5000
        self.port2 = 5002
        self.prot = "tcp"
        self.prot_others = ["udp", "icmp"]
        self.wanemsession2 = createWanemCliSession(1)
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
        self.configureNAT()

    def after(self):
        self.pt_tunnel2 = 'test2'
        for mode in [2, 3]:
            for interface in self.interfaces:
                self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
                self.spsessions[2].execute("no cli session paging enable")
                cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if ('system router rtr3' in x or 'system router rtr4' in x)and "security-mode" in x]
                for i in range(len(cmds)):
                    self.spsessions[2].execute('%s %d' % (' '.join(cmds[i].split()[:6]), mode))

            self.step.genStep("2. Configure the Inbound Port Forwarding Rules to forward TCP traffic to port %d on tgb" % self.port)
            self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
            self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service|0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,tcp service"') % (self.port, self.prot, self.tb_para['TG2_DPIP'], self.port, self.port2, self.prot, self.tb_para['TG4_DPIP'], self.port2))
            self.spsessions[2].execute('show system dnat-rules')

            self.step.genStep("3. Configure the return path route")
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel2)
            time.sleep(10)
            self.spsessions[2].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP2_APPIP']))
            self.spsessions[2].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel2, self.tb_para['SP4_APPIP']))
            self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
            self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel2)
            self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel)
            self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel2)

            deleteRoutePolicies(self.spsessions[2])
            self.spsessions[2].execute("route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot, self.port))
            self.spsessions[2].execute("route-map map1 20 match matchstr protocol:%s,either_port:%d" % (self.prot, self.port2))
            self.spsessions[2].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)
            self.spsessions[2].execute('route-map map1 20 set tunnel %s if-down pass-through' % self.pt_tunnel2)

            self.step.genStep("4. Start traffic from WanEm")
            self.sendTraffic2(self.prot)

            self.step.genStep("5. Verify that traffic reaches iperf udp server, Verify the information is correct in the flow details")
            assert_true(self.verifyFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=self.prot, tunnel=self.pt_tunnel))
            assert_true(self.verifyFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=self.prot, tunnel=self.pt_tunnel2))
            self.verifyPTFlow2()

            self.step.genStep("6. Stop the traffic change the rule to allow %s traffic instead of %s on same port, Verify that traffic doesn't flow" % (self.prot_others[0], self.prot))
            self.verifyWrongProtNoTraffic2(self.prot_others[0])

            self.step.genStep("7. Stop the traffic and change the fule to allow %s traffic, Verify that traffic doesn't flow" % self.prot_others[1])
            self.verifyWrongProtNoTraffic2(self.prot_others[1])

            self.step.genStep("8. Change to port 80, Start traffic again and verify that traffic doesn't flow")
            self.verifyWrongPortNoTraffic2(80)

            self.step.genStep("9. Change source IP/Subnet to exclude the WanEm, Change port to %d, Verify that traffic doesn't flow" % self.port)
            self.verifyExcludeSrcIPNoTraffic2('%s/32' % ('.'.join(re.split(r'\.', self.tb_para['WANEM1_ETH2_PUBLICIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep("10. Change destination IP/Subnet to exclude Ecorg Wan Interfaces, Change Source IP/Subnet to include WanEm Interfaces, Start traffic and verify that it's still dropped at the firewall")
            self.verifyExcludeDestIPNoTraffic2('%s/32' % ('.'.join(re.split(r'\.', self.tb_para['SP2_WAN0_PUBLICIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep("11. Change back to correct source and destination IP's and port %d with UDP protocol, Restart the traffic, Verify that traffic flows without any issues and flow details show the correct flow information" % self.port)
            self.verifyIncludeSrcDestIPNoTraffic2(self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP'], self.prot)

            self.step.genStep("12. Change the setting to stateful firewall with snat, and repeat the above steps")

    def test_PortForwarding4PortILRMTCP(self):
        self.systemInboundPortForwardingTemp()

    def verifyPTFlow2(self):
        loop_times = 0
        self.step.genInfo("Check if via passthrough tunnel and NATed")
        for loop_times in range(6):
            details = self.getFlowDetailRest(val=str(self.port), other_app='yes')
            if len(details) > 0:
                if self.beyond8200:
                    if "NAT" in details and "WAN DNAT" in details['NAT'] and 'NAT type' in details['NAT'][
                        'WAN DNAT']:
                        if details['NAT']['WAN DNAT']['NAT type'] == "dest-nat" and details['NAT']['WAN DNAT'][
                            'NAT IP'] == self.tb_para["SP2_APPIP"] \
                                and details['NAT']['WAN DNAT']['NAT Port'] == str(self.port):
                            found = True
                            break
                    else:
                        time.sleep(2)
                else:
                    if 'NAT' in list(details.keys()):
                        assert_equal(details['NAT']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT']['NAT']['NAT Port'], str(self.port))
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['Original IP'] == self.tb_para["SP2_APPIP"])
                        if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['NAT IP'] == self.tb_para["SP2_APPIP"])
                    if 'NAT Info' in list(details.keys()):
                        assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['Original IP'] == self.tb_para["SP2_APPIP"])
                        if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['NAT IP'] == self.tb_para["SP2_APPIP"])
                    if 'NAT Info (Passthrough)' in list(details.keys()):
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'], "Forward NAT")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'], self.tb_para["SP2_APPIP"])
                    break

            details = self.getFlowDetailRest(val=str(self.port2), other_app='yes')
            if len(details) > 0:
                if self.beyond8200:
                    if "NAT" in details and "WAN DNAT" in details['NAT'] and 'NAT type' in details['NAT'][
                        'WAN DNAT']:
                        if details['NAT']['WAN DNAT']['NAT type'] == "dest-nat" and details['NAT']['WAN DNAT'][
                            'NAT IP'] == self.tb_para["SP4_APPIP"] \
                                and details['NAT']['WAN DNAT']['NAT Port'] == str(self.port2):
                            found = True
                            break
                    else:
                        time.sleep(2)
                else:
                    if 'NAT' in list(details.keys()):
                        assert_equal(details['NAT']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT']['NAT']['NAT Port'], str(self.port2))
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        assert_equal(details['NAT']['NAT']['Original IP'], self.tb_para["SP4_APPIP"])
                    if 'NAT Info' in list(details.keys()):
                        assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port2))
                        assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                        assert_equal(details['NAT Info']['NAT']['Original IP'], self.tb_para["SP4_APPIP"])
                    if 'NAT Info (Passthrough)' in list(details.keys()):
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port2))
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['Original IP'] == self.tb_para["SP4_APPIP"])
                        if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['NAT IP'] == self.tb_para["SP4_APPIP"])
                    break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def verifyWrongProtNoTraffic2(self, prot):
        self.wanemsession.execute("killall iperf")
        self.wanemsession2.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service|0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (self.port, prot, self.tb_para['TG2_DPIP'], self.port, self.port2, prot, self.tb_para['TG4_DPIP'], self.port2))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic2(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)
        self.verifyNoFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=prot, tunnel=self.pt_tunnel2)

    def verifyExcludeSrcIPNoTraffic2(self, sip, prot):
        self.wanemsession.execute("killall iperf")
        self.wanemsession2.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "%s,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service|%s,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (sip, self.port, prot, self.tb_para['TG2_DPIP'], self.port, sip, self.port2, prot, self.tb_para['TG4_DPIP'], self.port2))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic2(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)
        self.verifyNoFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=prot, tunnel=self.pt_tunnel2)

    def verifyExcludeDestIPNoTraffic2(self, dip, prot):
        self.wanemsession.execute("killall iperf")
        self.wanemsession2.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,%s,%d,%s,%s,%d,false,port forwarding service|0.0.0.0/0,%s,%d,%s,%s,%d,false,port forwarding service"') % (dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port, dip, self.port2, prot, self.tb_para['TG4_DPIP'], self.port2))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic2(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)
        self.verifyNoFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=prot, tunnel=self.pt_tunnel2)

    def verifyIncludeSrcDestIPNoTraffic2(self, sip, dip, prot):
        self.wanemsession.execute("killall iperf")
        self.wanemsession2.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute('system dnat-rules add "%s,%s,%d,%s,%s,%d,false,port forwarding service|%s,%s,%d,%s,%s,%d,false,port forwarding service"' % (sip, dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port, self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP'], self.port2, prot, self.tb_para['TG4_DPIP'], self.port2))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic2(prot)
        self.verifyFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)
        self.verifyFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=prot, tunnel=self.pt_tunnel2)

    def verifyWrongPortNoTraffic2(self, port):
        self.wanemsession.execute("killall iperf")
        self.wanemsession2.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service|0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (port, self.prot, self.tb_para['TG2_DPIP'], port, port, self.prot, self.tb_para['TG4_DPIP'], port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic2(self.prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=self.prot, tunnel=self.pt_tunnel)
        self.verifyNoFlows(ports=[str(self.port2)], ips=[self.tb_para['WANEM2_DPIP2'], self.tb_para['TG4_DPIP']], prot=self.prot, tunnel=self.pt_tunnel2)

    def sendTraffic2(self, prot):
        if prot == "udp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port)
            self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port2)
            time.sleep(2)
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 10 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))
            self.wanemsession2.execute('nohup iperf -c %s -u -p %d -t 10 &' % (self.tb_para['SP4_APPIP'], self.port2))
            time.sleep(10)
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))
            self.wanemsession2.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tb_para['SP4_APPIP'], self.port2))
        elif prot == "tcp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port)
            self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port2)
            time.sleep(2)
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))
            self.wanemsession2.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tb_para['SP4_APPIP'], self.port2))

    def tearDown_Case(self):
        self.wanemsession2.execute("killall iperf")
        self.wanemsession2.close()
        self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
        self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel2)
