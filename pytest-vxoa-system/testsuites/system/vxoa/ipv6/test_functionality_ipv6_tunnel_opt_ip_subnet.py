import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelOptIPSubnet
]
class TestFunctionalityIPV6TunnelOptIPSubnet(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30541: Optimization Policies with IPv6 Source and Destination Subnets
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.is_ipv4_traffic = False
        self.is_ipv6_traffic = True
        self.prots = ["icmp"]

    def configPolicy(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")
            self.spsessions[i].execute("opt-map map1 10 match matchstr src_ip:%s:/64,dst_ip:%s:/64" % (":".join(self.tb_para["TG1_DPIPV6"].lower().split(":")[:5]), ":".join(self.tb_para["TG2_DPIPV6"].lower().split(":")[:5])))
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable")

    def verifyDetails(self, prot,tunnel=None):
        self.step.genInfo("Sleep for 10 sec")
        time.sleep(10)
        try_times = 1
        details = None
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:
                    flow_details = self.getFlowDetailRest(val=self.port[0])
                    if "Optimization" in list(flow_details['General'].keys()):
                        details = flow_details['General']['Optimization']
                    if "Optimization" in list(flow_details.keys()):
                        details = flow_details['Optimization']['Optimization']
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

    def after(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")

    def test_FunctionalityIPV6TunnelOptIPSubnet(self):
        self.systemVxoaIPV6Temp()



