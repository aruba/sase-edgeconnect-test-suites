import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_vrf_dns_resolver_temp import *

pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_tc06_DNS_resolver_portal_registration_default_DNS_ping_without_seg
]
class TestVrfDnsResolverPortalRegDefaultDnsPingWithoutSeg(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-: Testcase to verify portal reachability and registration with default DNS servers and
    without segment option provided in ping traffic
    BUG-ID: VXOA-52307
    author: mchavda
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrf_blue = self.all_segments[0]

    def test_tc06_DNS_resolver_portal_registration_default_DNS_ping_without_seg(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[self.dst_ip_localdns[0], self.dst_ip_localdns[1],
                                                      self.dst_ip_localdns[2]],
                                         srcinf=self.interfaces,
                                         vrf_ids=[self.blue_segment_id, self.red_segment_id, self.green_segment_id])
        self.cloudPortalConfig(primaryIp=self.portal_host1, verifyConnectivity=False)
        time.sleep(100)
        self.cloudPortalConfig(primaryIp=self.portal_host)
        time.sleep(200)
        self.spsession[self.sp1['name']].execute("ping {} -c 10".format(self.portal_host))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': '{0} ({1})'.format(self.vrf_blue, self.blue_segment_id)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp1, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan0},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': '{0} ({1})'.format(self.vrf_blue, self.blue_segment_id)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan0, dst_ip=self.dst_ip_localdns[0], sp=self.sp2, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
