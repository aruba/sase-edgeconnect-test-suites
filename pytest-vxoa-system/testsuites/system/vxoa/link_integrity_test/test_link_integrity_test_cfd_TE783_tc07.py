import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.CFD_TE783,
    pytest.mark.test_link_integrity_test_cfd_TE783_tc07
]
class TestLinkIntegrityTestCFDTE783TC07(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """
    Jira ID: VXOA-60397
    CFD automation, TE-783
    Verify link integrity iperf and tcpperf test with changing the bandwidth between the appliances.
    author:Daneswari
    """
    def init(self):
        self.app1,self.app2 = self.appliance_nepks

    def test_link_integrity_test_cfd_TE783_tc07(self):
        self.step.genInfo("check status of link integrity test")
        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="500",duration="10",testprogram="iperf",path="pass-through",dscp="any")
        #self.wait_to_complete_test()
        self.get_result_iperf(self.app2)

        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="700", duration="10", testprogram="tcpperf", path="pass-through", dscp="any")
        #self.wait_to_complete_test()
        self.get_result_tcpperf(self.app2)

