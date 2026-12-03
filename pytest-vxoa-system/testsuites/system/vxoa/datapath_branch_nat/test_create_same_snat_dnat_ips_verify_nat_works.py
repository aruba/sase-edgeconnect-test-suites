import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_same_snat_dnat_ips_verify_nat_works,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateSameSnatAndDnatIpsVerifyNATWorks(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53405: Create same SNAT and DNAT ips and see if NAT works
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = (lab_credentials.get('ip_2396') + "/32")
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")

    def test_create_same_snat_dnat_ips_verify_nat_works(self):
        self.systemVxoaBranchNatTemp()

    def verifyFlow(self):
        self.step.genStep("Verify NAT SNAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.nat_ip, '0', self.sps[0])
        details = details_all['NAT']['LAN SNAT']
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify NAT DNAT info")
        details = details_all['NAT']['LAN DNAT']
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.nat_ip))
        assert_equal(details['Original IP'], self.nat_ip)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.dst_subnet.split("/")[0]))
        assert_equal(details['NAT IP'], self.dst_subnet.split("/")[0])
