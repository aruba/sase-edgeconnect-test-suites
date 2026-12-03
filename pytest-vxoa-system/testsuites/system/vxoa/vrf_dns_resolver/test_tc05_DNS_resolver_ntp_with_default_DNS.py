import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_vrf_dns_resolver_temp import *

pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver1,
    pytest.mark.test_tc05_DNS_resolver_ntp_with_default_DNS
]
class TestVrfDnsResolverNtpWithDefaultDns(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-58240: Testcase to verify date & time and NTP server domain name resolved with configured DNS server in appliance
    author: mchavda
    """
    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = [self.all_segments[0], self.all_segments[1], self.all_segments[2]]
        self.vrf_blue = self.all_segments[0]
        self.zones = ["Default", "Default", "Default"]

    def test_tc05_DNS_resolver_ntp_with_default_DNS(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[self.dst_ip_localdns[0], self.dst_ip_localdns[1],
                                                      self.dst_ip_globaldns[0]],
                                         srcinf=[self.interfaces[0], self.interfaces[1], 'any'],
                                         vrf_ids=[self.blue_segment_id, self.red_segment_id, self.default_segment_id])
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.ntp_server))
        self.sendallTraffic(src=self.sp1, internet_ip=self.ntp_server, src_type='sp', dst_type='internet',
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
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)

