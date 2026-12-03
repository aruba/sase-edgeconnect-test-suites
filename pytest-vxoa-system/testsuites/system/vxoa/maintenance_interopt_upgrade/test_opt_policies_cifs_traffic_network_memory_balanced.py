import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_inline,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestOptPoliciesCIFSTrafficNetworkMemoryBalanced
]
class TestOptPoliciesCIFSTrafficNetworkMemoryBalanced(SystemUpgradeOptPoliciesTrafficNetworkMemoryTemp, FlowsHelpers, TestCase):
    """
    vxoa-4208:TC#24_Optimization Policies for CIFS Traffic with Network Memory Balanced
    author: ytan
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        # self.prev_version = ['8.0']
        # self.next_version = ['8.1']
        self.opt = {}
        self.opt['Map Name'] = 'map1'
        self.opt['Priority in Map'] = '10'
        self.opt['Network Memory'] = 'Balanced'
        self.opt['CIFS Acceleration Configured'] = 'Yes'
        self.opt['Payload Compression'] = 'Yes'
        self.skip_errors = True

    def configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        self.step.genInfo("Add Opt Policies.")
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

        self.spsessions[0].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 any 445 dscp any vlan any")
        self.spsessions[0].execute(
            "opt-map map1 10 set protocol-specific cifs network-memory balanced payload enable header enable tcp enable")
        self.spsessions[0].execute("write memory")

        self.spsessions[1].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 445 any dscp any vlan any")
        self.spsessions[1].execute(
            "opt-map map1 10 set protocol-specific cifs network-memory balanced payload enable header enable tcp enable")
        self.spsessions[1].execute("write memory")

    def verifyRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true("cifs" in response and "balanced" in response)

    def test_OptPoliciesCIFSTrafficNetworkMemoryBalanced(self):
        self.systemUpgradeOptPoliciesTrafficNetworkMemoryTemp()
