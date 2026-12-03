import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc06_saas_app_optimization_breakout_internet_traffic
]
class TestSaasAppOptimizationBreakoutInternetTraffic(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-57988: Testcase for verification of user defined SaaS optimization in breakout internet traffic
    SaaS_009 -
    author: mchavda
    """
    def test_tc06_saas_app_optimization_breakout_internet_traffic(self):
        #self.interfaceConfig(sp=self.sp1, interface='wan1', state=False)
        self.verifyActiveDomainCli(domain=self.domain_ping)
        self.sendTraffic(tg=self.dst_sess1, domain=self.domain_ping)
        time.sleep(5)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_dst_ip1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.passthrough_inet1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.passthrough_inet1},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appName},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured',
             'value': 'No'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status',
             'value': 'No'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Configured',
             'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'SSL Acceleration Status',
             'value': 'No'}]
        assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_domain=self.domain_ping, sp=self.sp2, port=443,
                                          multiple_details=True, expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))

