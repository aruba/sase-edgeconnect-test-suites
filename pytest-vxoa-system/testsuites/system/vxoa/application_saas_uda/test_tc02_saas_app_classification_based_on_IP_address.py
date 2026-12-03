import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc02_saas_app_classification_based_on_IP_address
]
class TestSaasAppClassificationBasedOnIpAddress(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-57984: Testcase for verification of user defined SaaS classification based on IP address
    SaaS_004 -
    author: mchavda
    """
    def test_tc02_saas_app_classification_based_on_IP_address(self):
        self.sendTraffic(domain=self.domain_ping)
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            #{'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #    self.domain_ping},
            self.dns,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecvb},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            #{'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping},
            self.dns,
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'Yes'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))