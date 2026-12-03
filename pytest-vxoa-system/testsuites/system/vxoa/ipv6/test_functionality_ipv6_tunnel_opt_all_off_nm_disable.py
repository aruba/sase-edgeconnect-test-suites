import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelOptAllOffNMDisable
]
class TestFunctionalityIPV6TunnelOptAllOffNMDisable(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30578: Optimization Policies with Network Memory "Disabled" and, IP Header Compression, Payload Compression, and TCP Acceleration, All Off : IPv6 Tunnels and IPv6 & IPv4 Traffic
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.is_ipv4_traffic = True
        self.is_ipv6_traffic = True
        self.prots = ["tcp"]

    def configPolicy(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")
            self.spsessions[i].execute("opt-map map1 10 match matchstr protocol:tcp")
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific none network-memory disable payload disable header disable tcp disable")

    def verifyDetails(self, prot,tunnel=None):
        try_times = 1
        details = None
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:
                    temp = self.getFlowDetailRest(val=self.port[0])
                    if temp == {}:
                        flow_details = self.getFlowDetailRest(col=10, val=self.port[0])
                        if "Optimization" in list(flow_details['General'].keys()):
                            details = flow_details['General']['Optimization']
                        if "Optimization" in list(flow_details.keys()):
                            details = flow_details['Optimization']['Optimization']
                    else:
                        if "Optimization" in list(temp['General'].keys()):
                            details = temp['General']['Optimization']
                        if "Optimization" in list(temp.keys()):
                            details = temp['Optimization']['Optimization']
                else:
                    flow_details = self.getFlowDetailRest(val="0")
                    if "Optimization" in list(flow_details['General'].keys()):
                        details = flow_details['General']['Optimization']
                    if "Optimization" in list(flow_details.keys()):
                        details = flow_details['Optimization']['Optimization']
            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                self.step.genInfo(
                    'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                try_times += 1
                time.sleep(5)
                continue
            break

        assert_true(details['Map Name'] == "map1")
        assert_true(details['Priority in Map'] == "10")
        assert_true(details['Network Memory'] == "Disabled")
        assert_true(details['TCP Acceleration Status'] == "No")
        assert_true(details['Header Compression'] == "No")
        assert_true(details['Payload Compression'] == "No")

    def after(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")

    def test_FunctionalityIPV6TunnelOptAllOffNMDisable(self):
        self.systemVxoaIPV6Temp()



