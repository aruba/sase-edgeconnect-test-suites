import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelUserAppOpt
]
class TestFunctionalityIPV6TunnelUserAppOpt(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30603: User Defined Applications with IPv6 Addresses and selected in Optimization Policy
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
                self.spsessions[i].execute("no opt-map map1 10")
                self.spsessions[i].execute("no application 20")

                self.spsessions[i].execute("application 20 app10 protocol tcp src-ip %s/128 src-port any dst-ip %s/128 dst-port %s dscp any vlan any" %
                    (self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower(), self.port[0]))
            self.spsessions[i].execute("opt-map map1 10 match matchstr application:app10")
            self.spsessions[i].execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable")
        self.step.genStep("And tg router on vxb")
        spb_cmd = [("no subnet " + lab_credentials.get('ip_0685') + "/24"),
                   ("no subnet " + lab_credentials.get('ip6_0845') + "/64"),
                   ("subnet " + lab_credentials.get('ip_0685') + "/24"),
                   ("subnet " + lab_credentials.get('ip6_0845') + "/64")]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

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
        assert_true(details['TCP Acceleration Status'] == "Yes")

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
                    self.spsessions[i].execute("no opt-map map1 10")
                    self.spsessions[i].execute("no application 20")

    def test_FunctionalityIPV6TunnelUserAppOpt(self):
        self.systemVxoaIPV6Temp()



