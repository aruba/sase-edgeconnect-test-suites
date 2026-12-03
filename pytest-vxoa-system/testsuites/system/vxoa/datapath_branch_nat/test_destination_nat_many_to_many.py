import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_destination_nat_many_to_many
]
class TestDestinationNATManyToMany(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50265:Configure inbound nat for range of ip (many:many) addresses and verify that dnat is working
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        # choose "any" in UI
        self.src_subnet = ("0.0.0.0/0")
        # self.dst_subnet = "<redacted-ip>/24"
        self.dst_subnet = (lab_credentials.get('ip_2906') + "/24")
        self.nat_ip = (lab_credentials.get('ip_2909'))
        self.trans_src = ""
        self.trans_dst = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '0'+'/24'

    def configNATPool(self, sp):
        pass

    def test_destination_nat_many_to_many(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])['NAT'][self.tab]

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '13'))
        assert_equal(details['Original IP'], re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '13')

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)
