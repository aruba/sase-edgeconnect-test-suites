import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_destination_nat_with_port_range
]
class TestDestinationNATWithPortRange(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53413:Create a destination port translation for port range and verify that it works.
    Translated Destination Port & Destination Port must have the same range
    Translated Destination Port & Destination Port cannot have overlapping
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
        self.dst_port = "500-600"
        self.trans_dport = "700-800"
        self.proto = "tcp"

    def configNATPool(self, sp):
        pass

    def sendTraffic(self):
        self.tgb['tgsess'].execute('nohup iperf -s -p 700 &')
        self.tga['tgsess'].execute(
            'nohup iperf -c %s -t 1000 -b 10.000000M -p 500 &' % self.nat_ip)
        self.step.genStep("Send traffic already")
        time.sleep(60)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('killall iperf')
        self.tgb['tgsess'].execute('killall iperf')

    def test_destination_nat_with_port_range(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '500', self.sps[0])['NAT'][self.tab]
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
            "Verify Original Port: Actual: %s, Expected: %s." % (details['Original Port'], '700'))
        assert_equal(details['Original Port'], '700')

        self.step.genInfo("Verify  NAT Port: Actual: %s, Expected: %s." % (details['NAT Port'], '500'))
        assert_equal(details['NAT Port'], '500')