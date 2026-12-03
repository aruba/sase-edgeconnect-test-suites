import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelUserAppACL
]
class TestFunctionalityIPV6TunnelUserAppACL(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30604: User Defined Applications with IPv6 Addresses and selected in ACL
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
        self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
        self.beyond819 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))
    def configPolicy(self):
        for i in range(1):
            self.step.genInfo("self.beyond818: %s" % self.beyond818)
            if self.beyond818:
                self.step.genInfo("Configure application using orchestrator")
                self.user_defined_apps = [
                    # [Priority, Application, Protocol, Source IP, Source Port, Dest IP, Dest Port, DSCP, Interface]
                    [1, 'app10', 'tcp', '%s/128'% self.tb_para["TG1_DPIPV6"].lower(), 0, '%s/128' % self.tb_para["TG2_DPIPV6"].lower(), self.port[0], 'any', 'any']
                ]
                self.configUDAByGMS()
            else:
                self.step.genInfo("Configure application on appliance")
                self.spsessions[i].execute("no route-map map1 10")
                self.spsessions[i].execute("no access-list acl_test")
                self.spsessions[i].execute("no application 20")

                self.spsessions[i].execute("application 20 app10 protocol tcp src-ip %s/128 src-port any dst-ip %s/128 dst-port %s dscp any vlan any" %
                    (self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower(), self.port[0]))

            self.spsessions[i].execute("access-list acl_test 10 permit matchstr application:app10")
            self.spsessions[i].execute("route-map map1 10 match acl acl_test")
            self.spsessions[i].execute("route-map map1 10 set auto-optimize if-down pass-through")

    def verifyDetails(self, prot,tunnel=None):
        self.step.genInfo("Sleep for 10 sec")
        time.sleep(10)
        try_times = 1
        details = None
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:
                    details = self.getFlowDetailRest(val=self.port[0])['General']['Route']
                else:
                    details = self.getFlowDetailRest(val="0")['General']['Route']
            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                self.step.genInfo(
                    'getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                try_times += 1
                time.sleep(5)
                continue
            break

        assert_true(details['Map Name'] == "map1")
        if self.beyond819:
            assert_true(details['Priority in Map (ACL)'] == "10 (ACL: 10)")
        else:
            assert_true(details['Priority in Map'] == "10")
        assert_true("app10" in details['Application'])

    def after(self):
        for i in range(1):
            for i in range(1):
                self.step.genInfo("self.beyond818: %s" % self.beyond818)
                if self.beyond818:
                    self.step.genInfo("Delete application using orchestrator")
                    deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % 1)
                    time.sleep(60)
                else:
                    self.spsessions[i].execute("no route-map map1 10")
                    self.spsessions[i].execute("no access-list acl_test")
                    self.spsessions[i].execute("no application 20")

    def test_FunctionalityIPV6TunnelUserAppACL(self):
        self.systemVxoaIPV6Temp()



