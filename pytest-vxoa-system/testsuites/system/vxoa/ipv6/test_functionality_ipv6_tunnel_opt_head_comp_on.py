import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelOptHeadCompOn
]
class TestFunctionalityIPV6TunnelOptHeadCompOn(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30545: Optimization Policies with IP Header Compression On : IPv6 Tunnels and IPv6 & IPv4 Traffic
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
        self.prots = ["icmp"]

    def configPolicy(self):
        self.__modifyApplicationPriority()
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")
            self.spsessions[i].execute("opt-map map1 10 match matchstr application:icmp")
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable")

    def verifyDetails(self, prot,tunnel=None):
        self.step.genInfo("Sleep for 10 sec")
        time.sleep(20)
        try_times = 1
        details = None
        logger.info("******verifying protocol*******")
        logger.info(prot)
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:
                    flow_details = self.getFlowDetailRest(val=self.port[0],tunnel=tunnel)
                    if "Optimization" in list(flow_details['General'].keys()):
                        details = flow_details['General']['Optimization']
                    if "Optimization" in list(flow_details.keys()):
                        details = flow_details['Optimization']['Optimization']
                else:
                    flow_details = self.getFlowDetailRest(val="0",tunnel=tunnel)
                    logger.info(flow_details)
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
        logger.info(details)
        assert_true(details['Map Name'] == "map1")
        assert_true(details['Priority in Map'] == "10")
        assert_true(details['Header Compression'] == "Yes")

    def after(self):
        for i in range(1):
            self.spsessions[i].execute("no opt-map map1 10")
        data = {
            "port": 0,
            "protocol": 58,
            "name": "Ipv6-icmp",
            "description": "ICMP for IPv6",
            "priority": 50,
            "disabled": "false"
        }
        ret = postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (0, 58), data)
        time.sleep(60)

    def test_FunctionalityIPV6TunnelOptHeadCompOn(self):
        self.systemVxoaIPV6Temp()

    def __modifyApplicationPriority(self):
        self.step.genStep("Modify application priority.")
        data = {
            "port": 0,
            "protocol": 58,
            "name": "Ipv6-icmp",
            "description": "ICMP for IPv6",
            "priority": 5,
            "disabled": "false"
        }
        ret = postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (0, 58), data)
        time.sleep(60)



