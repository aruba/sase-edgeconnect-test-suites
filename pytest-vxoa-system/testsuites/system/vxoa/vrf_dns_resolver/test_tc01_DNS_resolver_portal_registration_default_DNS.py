import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_vrf_dns_resolver_temp import *

pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_tc01_DNS_resolver_portal_registration_default_DNS
]
class TestVrfDnsResolverPortalRegDefaultDns(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-58236: Testcase to verify portal reachability and registration with default DNS servers
    BUG-ID: VXOA-52307
    author: mchavda
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrf_blue = self.all_segments[0]

    def test_tc01_DNS_resolver_portal_registration_default_DNS(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[self.dst_ip_localdns[0], self.dst_ip_localdns[1],
                                                      self.dst_ip_globaldns[0]],
                                         srcinf=self.interfaces,
                                         vrf_ids=[self.blue_segment_id, self.red_segment_id, self.default_segment_id])
        # Second portal support removed so we configure second portal but not verifying reachability of it.
        # After 100 sec sleep, will register first portal name and verifying reachability and appropriate DNS traffic.
        self.cloudPortalConfig(primaryIp=self.portal_host1, verifyConnectivity=False)
        self.cloudPortalConfig(primaryIp=self.portal_host)
        self.sendallTraffic(src=self.sp1, internet_ip=self.portal_host, src_type='sp', dst_type='internet',
                            seg=self.vrf_blue, ping_sp=True, ping=False, use_only_seg=True)
        time.sleep(100)
        self.sendallTraffic(src=self.sp1, internet_ip=self.portal_host, src_type='sp', dst_type='internet',
                            seg=self.vrf_blue, ping_sp=True, ping=False, use_only_seg=True)

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp1, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        self.sendallTraffic(src=self.sp1, internet_ip=self.portal_host, src_type='sp',
                            dst_type='internet',
                            seg=self.vrf_blue, ping_sp=True, ping=False, use_only_seg=True)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp2, port=53,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details))
