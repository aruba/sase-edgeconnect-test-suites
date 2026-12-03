import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc04_saas_app_decrypt_and_do_not_decrypt_ssl_traffic
]
class TestSaasAppDecryptAndDoNotDecryptSslTraffic(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-57986: Testcase for verification of decrypt and do not deccrypt SSL traffic
    SaaS_0012 - Verification of user defined SaaS optimization with "Do not decrypt SSL traffic" is checked
    SaaS_0013 - Verification of user defined SaaS optimization with decryption of SSL traffic with built-in CA certificate
    author: mchavda
    """

    def test_tc04_saas_app_decrypt_and_do_not_decrypt_ssl_traffic(self):
        self.doNotDecryptSslTraffic()
        self.sendTraffic(domain=self.domain_ping)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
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
             'value': 'No'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp1, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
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
             'value': 'No'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_domain=self.domain_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))
        self.abortTraffic()
        self.decryptUseCaCertificate()
        time.sleep(320)
        self.sendTraffic(domain=self.domain_ping)
        time.sleep(5)

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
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
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ip1},
            # {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value':
            #     self.domain_ping + " " + self.flow_dst_domain},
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
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

    def after(self):
        self.decryptUseCaCertificate()
