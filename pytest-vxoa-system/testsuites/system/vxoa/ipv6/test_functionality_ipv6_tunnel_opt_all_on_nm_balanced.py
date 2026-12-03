import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelOptAllOnNMBalanced
]
class TestFunctionalityIPV6TunnelOptAllOnNMBalanced(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30573: Optimization Policies with Network Memory Balanced and, IP Header Compression, Payload Compression, and TCP Acceleration, All On : IPv6 Tunnels and IPv6 & IPv4 Traffic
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
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable")
        self.step.genStep("And tg router on vxb")
        # subnet = {
        #     "prefix": {
        #
        #     }
        # }
        # res1 = appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, subnet, self.sps[1])
        spb_cmd = [("no subnet " + lab_credentials.get('ip_0685') + "/24"),
                   ("no subnet " + lab_credentials.get('ip6_0845') + "/64"),
                   ("subnet " + lab_credentials.get('ip_0685') + "/24"),
                   ("subnet " + lab_credentials.get('ip6_0845') + "/64")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

    def verifyDetails(self, prot,tunnel=None):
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
        assert_true(details['Network Memory'] == "Balanced")
        assert_true(details['TCP Acceleration Status'] == "Yes")
        assert_true(details['Header Compression'] == "Yes")
        assert_true(details['Payload Compression'] == "Yes")

    def after(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")

    def test_FunctionalityIPV6TunnelOptAllOnNMBalanced(self):
        self.systemVxoaIPV6Temp()



