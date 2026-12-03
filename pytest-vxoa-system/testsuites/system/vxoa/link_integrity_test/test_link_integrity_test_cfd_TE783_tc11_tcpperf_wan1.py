import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.CFD_TE783,
    pytest.mark.test_link_integrity_test_cfd_TE783_tc11_tcpperf_wan1
]
class TestLinkIntegrityTestCFDTE783TC11(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """

    CFD automation: VXOA-66670 Link integrity test on wan1 interface is not working.
    Verify link integrity tcpperf test between the appliances works for underlay tunnels.
    author:Daneswari
    """
    def init(self):
        self.app1,self.app2 = self.appliance_nepks
        self.underlay_tunnel_wan1 = self.drive_data['wan_labels'][1] #INET1
        self.tunnel_ids = self.get_tunnel_ids(self.underlay_tunnel_wan1)
        self.tcpperf_port = 2153
        self.appa_ip = self.tb_params["ecva-wan1-ip"]
        self.appb_ip = self.tb_params["ecvb-wan1-ip"]

    def test_link_integrity_test_cfd_TE783_tc11(self):
        self.step.genInfo("check status of link integrity test")
        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="1000",duration="10",testprogram="tcpperf",path=self.tunnel_ids,dscp="any")
        #self.wait_to_complete_test()
        self.get_result_tcpperf(self.app2)

        time.sleep(90)
        tunnel_names = self.get_tunnel_name(self.underlay_tunnel_wan1)
        tunnel_name_a = tunnel_names[self.app1]
        tunnel_name_b = tunnel_names[self.app2]
        expected_flow_details_tx = [
            #Configured Tx Actionto_autoib-ecvb_INET1-INET1
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Configured Tx Action',
             'value':tunnel_name_a
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': tunnel_name_a
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': tunnel_name_a
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             }
        ]
        self.step.genStep("Verify Flow details")

        ecva_ip = self.tb_params['ecva-wan1-ip']
        #ecva_ip = '<redacted-ip>'
        ecvb_ip = self.tb_params['ecvb-wan1-ip']
        #ecvb_ip = "<redacted-ip>"

        #self.flow_index = 0
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=ecva_ip, dst_ip=ecvb_ip, sp=self.sp1, port=self.tcpperf_port, multiple_details=True,
                                          expected_flow_details=expected_flow_details_tx, ended_flow=True,
                                          end_time='5m'))

        expected_flow_details_tx[0]['value'] = tunnel_name_b
        expected_flow_details_tx[1]['value'] = tunnel_name_b
        expected_flow_details_tx[2]['value'] = tunnel_name_b

        assert_true(self.verifyFlowDetail(src_ip=ecvb_ip, dst_ip=ecva_ip, sp=self.sp2,port=self.tcpperf_port, multiple_details=True,
                                      expected_flow_details=expected_flow_details_tx,ended_flow=True, end_time='5m'))