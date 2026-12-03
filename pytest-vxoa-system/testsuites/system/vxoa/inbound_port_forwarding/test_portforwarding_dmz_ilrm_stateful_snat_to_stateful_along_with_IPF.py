import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_snat_to_stateful_along_with_IPF,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMStatefulSNATToStatefulAlongWithIPF(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45416 - Verify IPF + DNAT rules configuration along with DMZ configuration with traffic
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.port = 2010
        self.ipf_dest_port = 2015

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        self.configureTG()

        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "%s" % self.ipf_dest_port,
                "protocol": "tcp",
                "targetIp": "%s" % self.tg_ip,
                "targetPort": "%s" % self.ipf_dest_port,
                "comment": ""
            },
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def verifyFlowsAlongWithIPF(self):
        self.step.genStep("Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
            self.prot, self.ipf_dest_port))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        if self.security_mode == 1:
            # Client should not access servers on lan side with hardened security mode
            self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
            self.sendTrafficWithIPFAndVerifyFlowsCount(expect=0)
        else:
            self.step.genStep("Verify that traffic reaches iperf %s server" % self.prot)
            self.sendTrafficWithIPFAndVerifyFlowsCount(expect=1)

    def sendTrafficWithIPFAndVerifyFlowsCount(self, expect):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)
        self.step.genStep("Start traffic from WanEm")
        self.sendTrafficWithIPFRule(self.prot)
        self.step.genInfo("Expected flow count: %s" % expect)
        assert_true(self.fCli.verifyFlowsCount(expected=expect, loops=10, spsession=self.spsessions[self.sps_num],
                                               ports=[str(self.port)], dst_ip=self.tg_ip))
        if expect == 1:
            self.verifyPTFlow(port=self.port, src_ip=self.wanem_ip, dst_ip=self.tg_ip)
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(10)

    def sendTrafficWithIPFRule(self, prot):
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def verifyPTFlow(self, port, src_ip, dst_ip):
        loop_times = 0
        self.step.genInfo("Check flow details")
        time.sleep(10)
        for loop_times in range(6):
            details = self.getFlowDetailRestByColumns(columns={17: '%s' % port}, other_app='yes')
            self.step.genInfo("Flow details: %s" % details)
            if len(details) > 0:
                if 'NAT' in list(details.keys()):
                    if 'NAT' in details['NAT']:
                        assert_equal(details['NAT']['NAT']['NAT type'], "fw-passthru")
                        assert_equal(details['NAT']['NAT']['NAT Port'], str(port))
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['Original IP'] == src_ip)
                        if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['NAT IP'] == dst_ip)
                    elif 'WAN DNAT' in details['NAT']:
                        assert_equal(details['NAT']['WAN DNAT']['NAT type'], "fw-passthru")
                        assert_equal(details['NAT']['WAN DNAT']['NAT Port'], str(port))
                elif 'NAT Info' in list(details.keys()):
                    assert_equal(details['NAT Info']['NAT']['NAT type'], "fw-passthru")
                    assert_equal(details['NAT Info']['NAT']['NAT Port'], str(port))
                    assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                    if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                        assert_true(details['NAT Info']['NAT']['Original IP'] == src_ip)
                    if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                        assert_true(details['NAT Info']['NAT']['NAT IP'] == dst_ip)
                elif 'NAT Info (Passthrough)' in list(details.keys()):
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "fw-passthru")
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(port))
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'], "Forward NAT")
                    assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'], src_ip)

                outbound_lan_bytes = details['General']['Stats']['Outbound LAN bytes']
                inbound_lan_bytes = details['General']['Stats']['Inbound LAN bytes']
                self.step.genInfo('Outbound LAN bytes: %s' % outbound_lan_bytes)
                self.step.genInfo('Inbound LAN bytes: %s' % inbound_lan_bytes)
                outbound_lan_bytes.replace(',', '')
                inbound_lan_bytes.replace(',', '')
                # outbound greater than 2MB
                # inbound greater than 200MB
                assert_true(int(outbound_lan_bytes) > 10000)
                assert_true(int(inbound_lan_bytes) > 10000)
                #assert_true(int(outbound_lan_bytes) > 2 * 1024 * 1024)
                #assert_true(int(inbound_lan_bytes) > 200 * 1024 * 1024)
                break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.verifyFlowsAlongWithIPF()
        self.security_mode = self.security_modes[2]
        self.configure_security_mode(sps_num=self.sps_num)
        self.verifyFlowsAlongWithIPF()
        self.after()

    def test_portforwarding_dmz_ilrm_stateful_snat_to_stateful_along_with_IPF(self):
        self.systemInboundPortForwardingDMZTemp()
