import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_vrf_dns_resolver_temp import *

pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_tc04_DNS_resolver_ipsla_with_default_DNS
]
class TestVrfDnsResolverIpslaWithDefaultDns(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-58239: Testcase to verify ipsla domain name resolved with configured DNS servers
    author: mchavda
    """
    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = [self.all_segments[0], self.all_segments[1], self.all_segments[2]]
        self.vrf_blue = self.all_segments[0]
        self.zones = ["Default", "Default", "Default"]
        self.ipsla_manager = "MGR_ip-monitor_5"
        self.ipsla_opr = "OPR_ip-monitor_6"
        self.monitor_type = "ip-monitor"

    def test_tc04_DNS_resolver_ipsla_with_default_DNS(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[self.dst_ip_localdns[0], self.dst_ip_localdns[1],
                                                      self.dst_ip_globaldns[0]],
                                         srcinf=[self.interfaces[0], self.interfaces[1], 'any'],
                                         vrf_ids=[self.blue_segment_id, self.red_segment_id, self.default_segment_id])
        self.configureIPSLAForPing(self.sp1, monitor_type=self.monitor_type, port_name=self.dep_interfaces[1])
        time.sleep(32)
        self.checkalarm()
        self.ipsla_state_expected = "Up"
        self.checkIPSLAState()

        self.sendallTraffic(src=self.sp1, internet_ip=self.sp_ipsla, src_type='sp', dst_type='internet',
                            seg=self.vrf_blue, ping_sp=True, ping=False, use_only_seg=True)

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp1, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp2, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def after(self):
        self.deleteIPSLARule()



