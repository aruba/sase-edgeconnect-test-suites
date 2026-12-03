import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding,
    pytest.mark.test_PortForwarding2PortILRMVLANUDP,
    pytest.mark.skip()
]
class TestPortForwarding2PortILRMVLANUDP(SystemInboundPortForwardingTemp, TestCase):
    """
    VXOA-39990: Inbound Port Forwarding: VLAN Interface: UDP Traffic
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

        self.spsessions[2].execute("no cli session paging enable")
        cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router' in x and ("lan0" in x or "wan0" in x)]
        for i in range(len(cmds)):
            self.spsessions[2].execute('no %s' % ' '.join(cmds[i].split()[:3]))

        self.configureTG()
        self.tgs[0]['tgsess'].execute("ip route add %s via %s dev eth2" % (self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['SP2_WAN1_IP']))
        self.step.genInfo("Configure tg network done.")
        self.interfaces = ['wan1']

    def configVLAN(self, security_mode):
        self.step.genInfo("Configure sp2 wan1 vlan.")
        cmds = ["system router rtr4 ip %s /24 nexthop %s vlan %s" % (self.tb_para["SP2_WAN1_VLANIP"], self.tb_para["WANEM2_ETH2_VLANIP"], self.tb_para["WANEM2_ETH2_VLANID"]),
                "system router rtr4 ip %s outbound-max-bw 2000" % self.tb_para["SP2_WAN1_VLANIP"],
                "system router rtr4 ip %s security-mode %d" % (self.tb_para["SP2_WAN1_VLANIP"], security_mode)]
        for cmd in cmds:
            self.spsessions[2].execute(cmd)

        self.spsessions[2].execute("wr m")

    def test_PortForwarding2PortILRMVLANUDP(self):
        self.before()

        for mode in [2, 3]:
            for interface in self.interfaces:
                self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
                self.spsessions[2].execute("no cli session paging enable")
                cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr4' in x and "security-mode" in x]
                for i in range(len(cmds)):
                    self.spsessions[2].execute('%s %d' % (' '.join(cmds[i].split()[:6]), mode))

                self.configVLAN(mode)

                self.step.genStep(
                    "2. Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
                    self.prot, self.port))
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))

            self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service"') % (
            self.port, self.prot, self.tb_para['TG2_DPIP'], self.port))
            self.spsessions[2].execute('show system dnat-rules')

            self.step.genStep("3. Configure the return path route")
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
            time.sleep(10)
            self.spsessions[2].execute(
                ("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP2_WAN1_VLANIP']))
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
                                         ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                                         prot=self.prot, tunnel=self.pt_tunnel))
            self.verifyPTFlow()

            self.step.genStep(
                "6. Stop the traffic change the rule to allow %s traffic instead of %s on same port, Verify that traffic doesn't flow" % (
                self.prot_others[0], self.prot))
            self.verifyWrongProtNoTraffic(self.prot_others[0])

            self.step.genStep(
                "7. Stop the traffic and change the fule to allow %s traffic, Verify that traffic doesn't flow" %
                self.prot_others[1])
            self.verifyWrongProtNoTraffic(self.prot_others[1])

            self.step.genStep("8. Change to port 80, Start traffic again and verify that traffic doesn't flow")
            self.verifyWrongPortNoTraffic(80)

            self.step.genStep(
                "9. Change source IP/Subnet to exclude the WanEm, Change port to %d, Verify that traffic doesn't flow" % self.port)
            self.verifyExcludeSrcIPNoTraffic(
                '%s/32' % ('.'.join(re.split(r'\.', self.tb_para['WANEM2_ETH2_VLANIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep(
                "10. Change destination IP/Subnet to exclude Ecorg Wan Interfaces, Change Source IP/Subnet to include WanEm Interfaces, Start traffic and verify that it's still dropped at the firewall")
            self.verifyExcludeDestIPNoTraffic(
                '%s/32' % ('.'.join(re.split(r'\.', self.tb_para['WANEM2_ETH2_VLANIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep(
                "11. Change back to correct source and destination IP's and port %d with UDP protocol, Restart the traffic, Verify that traffic flows without any issues and flow details show the correct flow information" % self.port)
            self.verifyIncludeSrcDestIPNoTraffic(self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP'],
                                                 self.prot)

            self.step.genStep("12. Change the setting to stateful firewall with snat, and repeat the above steps")

        self.after()

    def verifyWrongProtNoTraffic(self, prot):
        self.wanemsession1.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(
            ('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (
            self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                           prot=prot, tunnel=self.pt_tunnel)

    def verifyExcludeSrcIPNoTraffic(self, sip, prot):
        self.wanemsession1.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "%s,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (
        sip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                           prot=prot, tunnel=self.pt_tunnel)

    def verifyExcludeDestIPNoTraffic(self, dip, prot):
        self.wanemsession1.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,%s,%d,%s,%s,%d,false,port forwarding service"') % (
        dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                           prot=prot, tunnel=self.pt_tunnel)

    def verifyIncludeSrcDestIPNoTraffic(self, sip, dip, prot):
        self.wanemsession1.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute('system dnat-rules add "%s,%s,%d,%s,%s,%d,false,port forwarding service"' % (
        sip, dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                         prot=prot, tunnel=self.pt_tunnel)

    def verifyWrongPortNoTraffic(self, port):
        self.wanemsession1.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(
            ('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (
            port, self.prot, self.tb_para['TG2_DPIP'], port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(self.prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM2_ETH2_VLANIP'], self.tb_para['TG2_DPIP']],
                           prot=self.prot, tunnel=self.pt_tunnel)

    def sendTraffic(self, prot):
        if prot == "udp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.wanemsession1.execute(
                'nohup iperf -c %s -u -p %d -t 10 &' % (self.tb_para['SP2_WAN1_VLANIP'], self.port))
            time.sleep(10)
            self.wanemsession1.execute(
                'nohup iperf -c %s -u -p %d -t 120 &' % (self.tb_para['SP2_WAN1_VLANIP'], self.port))
        elif prot == "tcp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.wanemsession1.execute(
                'nohup iperf -c %s -p %d -t 120 &' % (self.tb_para['SP2_WAN1_VLANIP'], self.port))

    def verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[2], ports=ports)['Flows']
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

    def verifyNoFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        found = False
        for i in range(20):
            found = False
            self.flows = self.fCli.getFlows(self.spsessions[2], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                return True
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        found = True
                        break
                if found:
                    pass
                else:
                    return True
            time.sleep(10)
        return False

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips or str(x[16]) in ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyPTFlow(self):
        loop_times = 0
        self.step.genInfo("Check if via passthrough tunnel and NATed")
        for loop_times in range(6):
            details = self.getFlowDetailRest(val=str(self.port), other_app='yes')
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
                            'NAT IP'] == self.tb_para["SP2_WAN1_VLANIP"] \
                                and details['NAT']['WAN DNAT']['NAT Port'] == str(self.port):
                            found = True
                            break
                    else:
                        time.sleep(2)
                else:
                    if 'NAT' in list(details.keys()):
                        assert_true(details['NAT']['NAT']['NAT type'] in ["dest-nat", "source-nat"])
                        if details['NAT']['NAT']['NAT type'] == "dest-nat":
                            assert_equal(details['NAT']['NAT']['NAT Port'], str(self.port))
                            assert_equal(details['NAT']['NAT']['NAT direction'], "inbound")
                        else:
                            assert_false(details['NAT']['NAT']['NAT Port'] == str(self.port))
                            assert_equal(details['NAT']['NAT']['NAT direction'], "outbound")
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['Original IP'] == self.tb_para["SP2_WAN1_VLANIP"])
                        if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['NAT IP'] == self.tb_para["SP2_WAN1_VLANIP"])
                    if 'NAT Info' in list(details.keys()):
                        assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['Original IP'] == self.tb_para["SP2_WAN1_VLANIP"])
                        if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['NAT IP'] == self.tb_para["SP2_WAN1_VLANIP"])
                    if 'NAT Info (Passthrough)' in list(details.keys()):
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'],
                                     "Forward NAT")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'],
                                     self.tb_para["SP2_WAN1_VLANIP"])
                    break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)



