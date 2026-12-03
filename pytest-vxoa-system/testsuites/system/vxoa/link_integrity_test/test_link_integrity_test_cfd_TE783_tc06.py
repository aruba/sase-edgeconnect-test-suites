import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.CFD_TE783,
    pytest.mark.test_link_integrity_test_cfd_TE783_tc06
]
class TestLinkIntegrityTestCFDTE783TC06(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """
    Jira ID: VXOA-60396
    CFD automation, TE-783
    Verify link integrity tcpperf test between the appliances works for pass-through-unshaped tunnels.
    author:Daneswari
    """
    def init(self):
        self.app1,self.app2 = self.appliance_nepks
        self.iperf_port = 2153
        self.tunnel = "Passthrough_" + self.source_interface_label + "_" + self.source_interface
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action','value': "pass-through"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Reason', 'value': 'policy pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': self.priority_map}
        ]
        #self.spsessionA = ApplianceSession(self.sp1)

    def test_link_integrity_test_cfd_TE783_tc06(self):
        self.step.genInfo("check status of link integrity test")
        self.wait_to_complete_test()
        self.step.genStep("wait for 150 seconds if any previous flows present in end flows to get clear")
        time.sleep(150)
        self.run_link_integrity_test(bw="1000",duration="10",testprogram="tcpperf",path="pass-through-unshaped",dscp="any")
        #self.wait_to_complete_test()
        self.verifyBuiltinPolicy(pthru_unshaped='TRUE', pthru_shaped='FALSE')
        self.verifyTunbugOutput(self.spsessionA, pthru_unshaped=1, pthru_shaped="no")
        self.get_result_tcpperf(self.app2)
        time.sleep(30)
        self.step.genStep("Verify Flow details")
        self.flow_count = 2

        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.appb_ip, dst_ip=self.appa_ip, sp=self.sp1, port=self.iperf_port,
                                    multiple_details=True, expected_flow_details=self.expected_flow_details, ended_flow=True, end_time='5m'))

