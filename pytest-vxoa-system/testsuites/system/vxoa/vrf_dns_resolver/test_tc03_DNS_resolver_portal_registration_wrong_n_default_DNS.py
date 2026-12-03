import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_vrf_dns_resolver_temp import *

pytestmark = [
    pytest.mark.system_test_vrf_dns_resolver,
    pytest.mark.test_tc03_DNS_resolver_portal_registration_wrong_n_default_DNS
]
class TestVrfDnsResolverWrongPortalRegDefaultDns(SystemVxoaVrfDNSResolverTemp, TestCase):
    """
    VXOA-58238: Testcase to verify portal host reachability and registration with unreachable DNS config and default DNS servers
    author: mchavda
    """
    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrf_green = self.all_segments[2]

    def test_tc03_DNS_resolver_portal_registration_wrong_n_default_DNS(self):
        self.configureDnsInAppliance_vrf(sp=self.sp1,
                                         dns_servers=[(lab_credentials.get('ip_0047')), (lab_credentials.get('ip_0169')),
                                                      self.dst_ip_globaldns[0]],
                                         srcinf=self.interfaces,
                                         vrf_ids=[self.blue_segment_id, self.red_segment_id, self.default_segment_id])
        self.cloudPortalConfig(primaryIp=self.portal_host1, verifyConnectivity=False)
        time.sleep(100)
        self.cloudPortalConfig(primaryIp=self.portal_host)
        time.sleep(200)

        self.sendallTraffic(src=self.sp1, internet_ip=self.portal_host,
                            src_type='sp', dst_type='internet', seg=self.vrf_green, ping_sp=True, ping=False,
                            use_only_seg=True)
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.spa_lan2},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_globaldns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns {}".format(self.flow_dst_domain)}]
        assert_true(self.verifyFlowDetail(src_ip=self.spa_lan2, dst_ip=self.dst_ip_globaldns[0], sp=self.sp1, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details))



