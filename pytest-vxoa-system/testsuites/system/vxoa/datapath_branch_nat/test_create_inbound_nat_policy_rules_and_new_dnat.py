import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_inbound_nat_policy_rules_and_new_dnat
]
class TestCreateInboundNatPolicyRulesAndNewDnat(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53381:Configure inbound NAT policy rules and new d-nat rules and verify that new NAT works
    author: Roxanne
    If Inbound Policy NAT is set up on this flow, disable it and clean up resources.
    (Inbound Policy NAT is set up (get NAT IP) on wan side but is applied (translate pkt addr) on lan side.)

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

    def configNATPool(self, sp):
        pass

    def test_create_inbound_nat_policy_rules_and_new_dnat(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.step.genStep("Configure inbound NAT policy rules")
        self.spsessions[0].execute("nat-map map1 10 match matchstr either_ip:%s" % self.dst_subnet)
        self.spsessions[0].execute("nat-map map1 10 set nat-type %s direction %s nat-ip auto fallback disable" % (self.nat_type, self.direction))

    def after(self):
        self.spsessions[0].execute("no nat-map map1 10")

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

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

        self.step.genStep("Verify Policy NAT is empty ")
        details = details_all['NAT']['Policy NAT']
        assert_true("No NAT Information" in details)

