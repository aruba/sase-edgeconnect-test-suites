import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelUserAppQos
]
class TestFunctionalityIPV6TunnelUserAppQos(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30602: User Defined Applications with IPv6 Attributes and selected in in QoS Policy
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
        self.prots = ["tcp"]

    def configPolicy(self):
        for i in range(1):
            self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
            self.step.genInfo("self.beyond818: %s" % self.beyond818)
            if self.beyond818:
                self.step.genInfo("Configure application using orchestrator")
                self.user_defined_apps = [
                    # [Priority, Application, Protocol, Source IP, Source Port, Dest IP, Dest Port, DSCP, Interface]
                    [1, 'app10', 'tcp', '%s/128' % self.tb_para["TG1_DPIPV6"].lower(), 0,
                     '%s/128' % self.tb_para["TG2_DPIPV6"].lower(), self.port[0], 'any', 'any']
                ]
                self.configUDAByGMS()
            else:
                self.step.genInfo("Configure application on appliance")
                self.spsessions[i].execute("no qos-map map1 10")
                self.spsessions[i].execute("no application 20")

                self.spsessions[i].execute("application 20 app10 protocol tcp src-ip any-ipv6 src-port any dst-ip any-ipv6 dst-port %s dscp any vlan any" % self.port[0])
            self.spsessions[i].execute("qos-map map1 10 match matchstr application:app10")
            self.spsessions[i].execute("qos-map map1 10 set traffic-class 2 lan-qos trust-lan wan-qos trust-lan")

    def verifyDetails(self, prot,tunnel=None):
        self.step.genInfo("Sleep for 10 sec")
        time.sleep(10)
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
            for i in range(1):
                self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
                self.step.genInfo("self.beyond818: %s" % self.beyond818)
                if self.beyond818:
                    self.step.genInfo("Delete application using orchestrator")
                    deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % 1)
                    time.sleep(60)
                else:
                    self.spsessions[i].execute("no qos-map map1 10")
                    self.spsessions[i].execute("no application 20")

    def test_FunctionalityIPV6TunnelUserAppQos(self):
        self.systemVxoaIPV6Temp()



