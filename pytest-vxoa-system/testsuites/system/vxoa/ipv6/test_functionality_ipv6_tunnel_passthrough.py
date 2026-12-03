import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelPassThrough
]
class TestFunctionalityIPV6TunnelPassThrough(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """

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
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def configPolicy(self):
        for i in range(2):
            self.spsessions[i].execute("no route-map map1 10")
            self.spsessions[i].execute("route-map map1 10 match matchstr any")
            self.spsessions[i].execute("route-map map1 10 set pass-through shaped")

        #self.flow_dests = ["pass-through"]
        if self.beyond9600:
            # self.flow_dests = ["Passthrough_INET1_wan0:1 (BRIDGE wan0)"]
            self.flow_dests = ["pass-through"]
        else:
            self.flow_dests = ["Passthrough_MPLS1_wan0 (BRIDGE wan0)"]   #rel 9.0changes
        self.dests = ["via pass-through" ]
        time.sleep(30)

    def verifyDetails(self,prot,tunnel=None):
        try_times = 1
        details = None
        logger.info("*****verifying fvlow details******")
        logger.info(prot)
        logger.info(self.port[0])
        while (try_times < 10):
            try:
                if prot in ["udp", "tcp"]:

                    details = self.getFlowDetailRest(val=self.port[0])['General']['Route']
                    #assert_true(details['Tx Action'] == "pass-through")
                    logger.info(details)
                    logger.info(details['Tx Action'])
                    if self.beyond9600:
                        # assert_true(details['Tx Action'] == "Passthrough_INET1_wan0:1")
                        assert_true(details['Tx Action'] == "pass-through")
                    else:
                        assert_true(details['Tx Action'] == "Passthrough_MPLS1_wan0")

                else:
                    details = self.getFlowDetailRest(val="0")['General']['Route']
                    logger.info(details)
                    logger.info(details['Tx Action'])
                    if self.beyond9600:
                        assert_true(details['Tx Action'] == "pass-through-unshaped")
                    else:
                        assert_true(details['Tx Action'] == "pass-through-unshaped")  #rel 9.0 changes

            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                self.step.genInfo('getFlowDetailRest failed with error. Tried %d times.' % (try_times))
                try_times += 1
                time.sleep(5)
                continue
            break

    def after(self):
        for i in range(2):
            self.spsessions[i].execute("no route-map map1 10")

    def test_FunctionalityIPV6TunnelPassThrough(self):
        self.systemVxoaIPV6Temp()



