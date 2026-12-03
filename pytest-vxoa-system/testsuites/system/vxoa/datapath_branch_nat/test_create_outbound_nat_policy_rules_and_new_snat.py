import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_outbound_nat_policy_rules_and_new_snat,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateOutboundNatPolicyRulesAndNewSnat(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53380:Configure outbound NAT policy rules and new s-nat rules and verify that new NAT works
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_create_outbound_nat_policy_rules_and_new_snat(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.step.genStep("Configure outbound NAT policy rules")
        self.spsessions[0].execute("nat-map map1 10 match matchstr either_ip:%s" % self.trans_src)
        self.spsessions[0].execute("nat-map map1 10 set nat-type %s direction %s nat-ip auto fallback disable" % (self.nat_type, self.direction))

    def after(self):
        self.spsessions[0].execute("no nat-map map1 10")

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.tga['datapath_ip'], '0', self.sps[0])
        details = details_all['NAT'][self.tab]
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

        tx_action = details_all['General']['Route']['Tx Action']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[0]))
        assert_equal(tx_action, self.tunnel_names[0])

        self.step.genStep("Verify Policy NAT")
        details = details_all['NAT']['Policy NAT']
        #self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority in Map'], self.priority))
        #assert_equal(int(details['Priority in Map']), self.priority)

        #self.step.genInfo("Verify NAT flow state: Actual: %s, Expected: %s." % (details['NAT flow state'], 'Full NAT'))
        #assert_equal(details['NAT flow state'], 'Full NAT')
        # VXOA-54379, check NAT FAILED :Auto optimization
        # remove old steps, add new assert
        #self.step.genInfo("Verify NAT FAILED with auto opt")
        #assert_equal(details['NAT FAILED :'], "Auto optimization")


