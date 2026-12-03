import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_many_to_many,
    pytest.mark.datapath_branch_nat_mini
]
class TestSourceNATManyToMany(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50261:Create source nat for /24 subnets and verify that the addresses are natted correctly
    author: Roxanne

    """
    def init(self):
        self.src_subnet = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '0'+'/24'
        self.dst_subnet = re.findall(r'.*\.', self.tga['datapath_ip'])[0] + '0'+'/24'
        self.trans_src = (lab_credentials.get('ip_2393') + "/24")
        self.nat_ip = (lab_credentials.get('ip_2398'))
        # self.nat_ip = ["<redacted-ip>", "<redacted-ip>"]

    def configNATPool(self, sp):
        pass

    def test_source_nat_many_to_many(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.nat_ip, self.tga['datapath_ip'], '0', self.sps[0])['NAT'][self.tab]

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        if self.src_subnet.split("/")[1] == 32:
            assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
        else:
            assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(str(self.src_subnet)))

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)