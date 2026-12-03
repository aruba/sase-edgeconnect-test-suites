import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_saas_uda_temp import *

pytestmark = [
    pytest.mark.systemtest_saas_user_define_application,
    pytest.mark.systemtest_saas_user_define_application_vrf,
    pytest.mark.test_tc07_saas_app_optimization_with_hub_and_spoke
]
class TestSaasAppOptimizationWithHubAndSpoke(SystemVxoaSaasUdaTemp, TestCase):
    """
    VXOA-57989: Testcase for verification of user defined SaaS optimization with "Hub and Spoke" topology
    SaaS_0011 -
    author: mchavda
    """
    def test_tc07_saas_app_optimization_with_hub_and_spoke(self):
        self.configureNetworkRoleAndSite([self.sp1], role=1)
        BIOdetail = {'name': self.BIO2,
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     "topology": {"topologyType": 2, "hubs": [self.nepks[0]], "useRegions": False},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '3',
                     'internetPolicy': {
                        "policyList": ["backhaul_via_overlay", "local_breakout"],
                        "localBreakout": {"primary": [self.INET1], "backup": []},
                     'match': {"overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":"
                                             "{\"permit\":true, \"comment\":\"\"}}}},\"options\":"
                                             "{\"merge\":true,\"delDependent\":true}}"%self.BIO2}}}

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        time.sleep(70)
        self.verifyTunnelsUpCount(self.sp1, expected_tunnels=1)
        self.verifyTunnelsUpCount(self.sp2, expected_tunnels=1)
        self.interfaceConfig(sp=self.sp1, interface=self.dep_interfaces[1], state=False)
        self.verifyActiveDomainCli(domain=self.domain_ping)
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

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            BIOdetail = {'name': self.BIO2,
                         'wanPorts': {"primary": [self.MPLS1], "backup": []},
                         'boostTraffic': True,
                         'zoneId': 0,
                         'overlayFallbackOption': '1',
                         'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                            "localBreakout": {"primary": [self.INET1], "backup": []}},
                         'match': {
                             "overlayAcl": "{\"data\":{\"Overlay_saas_traffic\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.createBIO(BIOdetail=BIOdetail)
            self.configureNetworkRoleAndSite([self.sp1], role=0)
            self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
            self.verifyTunnelsUpCount(self.sp1, 1)
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            time.sleep(200)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



