import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelQosTC
]
class TestFunctionalityIPV6TunnelQosTC(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30513: QoS Policy with IPv6 LAN QoS & Related Traffic Class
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
            self.spsessions[i].execute("no qos-map map1 10")
            self.spsessions[i].execute("qos-map map1 10 match matchstr src_ip:%s:/64,dst_ip:%s:/64,either_port:0" % (":".join(self.tb_para["TG1_DPIPV6"].lower().split(":")[:5]), ":".join(self.tb_para["TG2_DPIPV6"].lower().split(":")[:5])))
            self.spsessions[i].execute("qos-map map1 10 set traffic-class 2 lan-qos trust-lan wan-qos trust-lan")
            time.sleep(20)

    def verifyDetails(self, prot,tunnel=None):
        try_times = 1
        details = None
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:
                    details = self.getFlowDetailRest(val=self.port[0])['General']['QoS']
                else:
                    details = self.getFlowDetailRest(val="0")['General']['QoS']
            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                self.step.genInfo(
                    'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                try_times += 1
                time.sleep(5)
                continue
            break

        assert_true(details['Map Name'] == "map1")
        assert_true(details['Priority in Map'] == "10")
        assert_true(details['Traffic Class Configured'] == "2")

    def after(self):
        for i in range(1):
            self.spsessions[i].execute("no qos-map map1 10")

    def test_FunctionalityIPV6TunnelQosTC(self):
        self.systemVxoaIPV6Temp()



