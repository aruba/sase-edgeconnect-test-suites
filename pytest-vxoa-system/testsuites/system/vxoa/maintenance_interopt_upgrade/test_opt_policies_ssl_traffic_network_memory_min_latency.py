import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_inline,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestOptPoliciesSSLTrafficNetworkMemoryMinLatency
]
class TestOptPoliciesSSLTrafficNetworkMemoryMinLatency(SystemUpgradeOptPoliciesTrafficNetworkMemoryTemp, FlowsHelpers, TestCase):
    """
    vxoa-4493:TC#35_Optimization Policies for SSL Traffic with Network Memory Minimize Latency
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        # self.prev_version = ['7.3']
        # self.next_version = ['8.1']
        self.opt = {}
        self.opt['Map Name'] = 'map1'
        self.opt['Priority in Map'] = '10'
        self.opt['Network Memory'] = 'Minimize Latency'
        self.opt['SSL Acceleration Configured'] = 'Yes'
        self.opt['Payload Compression'] = 'Yes'
        self.app_ports = {"ssl": 994}
        self.skip_errors = True

    def verifyFlow(self):
        """
        Send and verify TCP flow .
        """
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        time.sleep(10)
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

        for port in self.app_ports.values():
            self.spsessions[0].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 any %d dscp any vlan any" % port)
            self.spsessions[0].execute("opt-map map1 10 set protocol-specific ssl network-memory min-latency payload enable header enable tcp enable")
            self.spsessions[0].execute("write memory")

            self.spsessions[1].execute("opt-map map1 10 match protocol tcp any-ipv4 any-ipv4 %d any dscp any vlan any" % port)
            self.spsessions[1].execute("opt-map map1 10 set protocol-specific ssl network-memory min-latency payload enable header enable tcp enable")
            self.spsessions[1].execute("write memory")

    def verifyRules(self):
        """
        Verify configured Opt Map still exist.
        """
        self.step.genInfo("Verify Opt Policy rule exists.")
        response = self.spsessions[0].execute("show opt-map map1 10")
        assert_true("ssl" in response and "min-latency" in response)

    def test_OptPoliciesSSLTrafficNetworkMemoryMinLatency(self):
        self.systemUpgradeOptPoliciesTrafficNetworkMemoryTemp()

