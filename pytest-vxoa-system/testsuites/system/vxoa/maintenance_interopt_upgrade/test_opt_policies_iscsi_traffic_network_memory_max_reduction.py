import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_inline,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestOptPoliciesISCSITrafficNetworkMemoryMaxReduction
]
class TestOptPoliciesISCSITrafficNetworkMemoryMaxReduction(SystemUpgradeOptPoliciesTrafficNetworkMemoryTemp, FlowsHelpers, TestCase):
    """
    vxoa-4405:TC#31_Optimization Policies for ISCSI Traffic with Network Memory Maximize Reduction
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        # self.prev_version = ['7.3']
        # self.next_version = ['8.1']
        self.opt = {}
        self.opt['Map Name'] = 'map1'
        self.opt['Priority in Map'] = '10'
        self.opt['Network Memory'] = 'Maximize Reduction'
        self.opt['iSCSI Acceleration Configured'] = 'Yes'
        self.opt['Payload Compression'] = 'Yes'
        self.app_ports = {"iscsi": 860}
        self.skip_errors = True

    def verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        for port in self.app_ports.values():
            self.tgs[1]["tgsess"].execute("iperf -s -p %d &" % port)
            time.sleep(5)
            self.tgs[0]["tgsess"].execute("iperf -c %s -t 3600 -p %d &" % (self.tb_para["TG2_DPIP"], port))

            time.sleep(10)
            if len(self.opt) > 0:
                self.step.genStep("Get flow details - Optimization section.")

                try_times = 1
                details = None
                while (try_times < 10):
                    try:
                        details = self.getFlowDetailRest(val=str(port))
                        if "Optimization" in list(details['General'].keys()):
                            details = details['General']['Optimization']
                        if "Optimization" in list(details.keys()):
                            details = details['Optimization']['Optimization']
                    except (urllib.error.HTTPError, urllib.error.URLError) as e:
                        self.step.genInfo(
                            'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                        try_times += 1
                        time.sleep(5)
                        continue
                    break

                self.step.genStep("Verify option values are correct.")
                for opt_key, opt_value in self.opt.items():
                    assert_true(details[opt_key] == opt_value)

            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            time.sleep(2)

    def configRules(self):
        """
        Configure ACL, Route Policy, Optimization Policy, QoS Policy rules using CLI.
        """
        self.step.genInfo("Add Opt Policies.")
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])

        self.spsessions[0].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 any 860 dscp any vlan any")
        self.spsessions[0].execute("opt-map map1 10 set protocol-specific iscsi network-memory max-reduction payload enable header enable tcp enable")
        self.spsessions[0].execute("write memory")

        self.spsessions[1].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 860 any dscp any vlan any")
        self.spsessions[1].execute("opt-map map1 10 set protocol-specific iscsi network-memory max-reduction payload enable header enable tcp enable")
        self.spsessions[1].execute("write memory")

    def verifyRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true("iscsi" in response and "max-reduction" in response)

    def test_OptPoliciesISCSITrafficNetworkMemoryMaxReduction(self):
        self.systemUpgradeOptPoliciesTrafficNetworkMemoryTemp()

