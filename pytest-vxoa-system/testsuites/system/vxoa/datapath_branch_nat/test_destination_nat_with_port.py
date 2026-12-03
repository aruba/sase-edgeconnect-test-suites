import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_destination_nat_with_port
]
class TestDestinationNATWithPort(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-xxx:Create a destination port translation for one port entry and verify that it works.
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip'] + '/32'
        self.dst_port = "6001"
        self.trans_dport = "5001"
        self.proto = "udp"

    def configNATPool(self, sp):
        pass

    def sendTraffic(self):
        self.tgb['tgsess'].execute('nohup iperf -s -p %s -u &' % self.trans_dport)
        self.tga['tgsess'].execute(
            'nohup iperf -c %s -t 1000 -b 10.000000M -p %s -u &' % (self.nat_ip, self.dst_port))
        self.step.genStep("Send traffic already")
        time.sleep(60)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('pkill -9 iperf')
        self.tgb['tgsess'].execute('pkill -9 iperf')

    def test_destination_nat_with_port(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, self.dst_port, self.sps[0])['NAT'][self.tab]
        self.step.genInfo(
                "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genInfo(
            "Verify Original Port: Actual: %s, Expected: %s." % (details['Original Port'], self.trans_dport))
        assert_equal(details['Original Port'], self.trans_dport)

        self.step.genInfo("Verify  NAT Port: Actual: %s, Expected: %s." % (details['NAT Port'], self.dst_port))
        assert_equal(details['NAT Port'], self.dst_port)
