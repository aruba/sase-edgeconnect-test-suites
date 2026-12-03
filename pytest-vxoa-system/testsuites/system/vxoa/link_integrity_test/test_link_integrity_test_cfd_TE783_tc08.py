import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.CFD_TE783,
    pytest.mark.test_link_integrity_test_cfd_TE783_tc08
]
class TestLinkIntegrityTestCFDTE783TC08(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """
    Jira ID: VXOA-60398
    CFD automation, TE-783
    Verify  link integrity iperf and tcpperf test with changing DSCP values
    author:Daneswari
    """
    def init(self):
        self.app1,self.app2 = self.appliance_nepks

    def test_link_integrity_test_cfd_TE783_tc08(self):
        self.step.genInfo("check status of link integrity test")
        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="1000",duration="10",testprogram="iperf",path="pass-through",dscp="be")
        #self.wait_to_complete_test()
        self.get_result_iperf(self.app2)

        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="1000", duration="10", testprogram="tcpperf", path="pass-through", dscp="cs2")
        #self.wait_to_complete_test()
        self.get_result_tcpperf(self.app2)

