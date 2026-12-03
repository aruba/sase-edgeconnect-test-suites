import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_mini,
    pytest.mark.TestFunctionalityIPV6TunnelUserAppMod
]
class TestFunctionalityIPV6TunnelUserAppMod(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30582: Modifying User Defined Applications with IPv6 Addresses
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
                self.spsessions[i].execute("no route-map map1 10")
                self.spsessions[i].execute("no application 20")

                self.spsessions[i].execute("application 20 app10 protocol tcp src-ip %s/128 src-port any dst-ip %s/128 dst-port %s dscp any vlan any" %
                                       (self.tb_para["TG1_DPIPV6"].lower().split("/")[0], self.tb_para["TG2_DPIPV6"].lower().split("/")[0], self.port[0]))

            self.__modifyUserApp()
            self.spsessions[i].execute("route-map map1 10 match matchstr application:app10")
            # self.spsessions[i].execute("route-map map1 10 match acl acl_test")
            self.spsessions[i].execute("route-map map1 10 set auto-optimize if-down pass-through")

        time.sleep(20)

    def __modifyUserApp(self):

        self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
        self.step.genInfo("self.beyond818: %s" % self.beyond818)
        if self.beyond818:
            self.step.genInfo("Modify application using orchestrator")
            # udaModel = {"data": {}, "options": {"delDependent": "true", "merge": "true", "templateApply": "false"}}
            userApps = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)
            self.port[0] = "2013"
            userApps["1"]["dst_port"] = self.port[0]
            ret = postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % 1, userApps["1"])
            time.sleep(60)
        else:
            udaModel = {"data": {}, "options": {"delDependent": "true", "merge": "true", "templateApply": "false"}}
            userApps = applianceGet(RestURL.USER_APPS, "no")
            self.port[0] = "2013"
            userApps["20"]["dst_port_range"] = self.port[0]
            udaModel['data'] = userApps
            ret = appliancePost(RestURL.USER_APPS, udaModel, "no")

        self.step.genStep('Modify user defined application: %s' % ret)
        self.step.genInfo(ret)
        self.spsessions[0].execute("show application")
        time.sleep(20)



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
        assert_true(details['Priority in Map'] == "10")
        assert_true("app10" in details['Application'])

    def after(self):
        for i in range(1):
            self.beyond818 = compareApplianceVersion(self.spsessions[0], '8.1.8')
            self.step.genInfo("self.beyond818: %s" % self.beyond818)
            if self.beyond818:
                self.step.genInfo("Delete application using orchestrator")
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % 1)
                time.sleep(60)
            else:
                self.spsessions[i].execute("no route-map map1 10")
                self.spsessions[i].execute("no application 20")

        self.step.genInfo("Sleep for 5 sec")
        time.sleep(5)
        output = self.spsessions[0].execute("show application 20")
        assert_false("app10" in output)

    def test_FunctionalityIPV6TunnelUserAppMod(self):
        self.systemVxoaIPV6Temp()



