import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_learn_src_based_dns_cache,
    pytest.mark.test_tc04_SB_DNS_Cache_vrf_domain2_new_generic_entry_created
]
class TestVrfSBDnsCacheVrfDomain2NewGenericEntryCreated(SystemVxoaVrfSrcBasedDNSCacheTemp, TestCase):
    """
    VXOA--59064: Testcase to verify that specific DNS cache entry is created and used when domain2 is accessed from
    RED, GREEN and BLUE segment clients with different IP addresses
    author: mchavda
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "red", "green"]
        self.zones = ["Default", "Default","Default"]
        self.get_all_seg_ids()

    def test_tc04_SB_DNS_Cache_vrf_domain2_new_generic_entry_created(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.flush_dns_Cache(sp=self.sp1)
        time.sleep(30)
        self.verify_HTTPS_Traffic(tg=self.src_sess1, domain=self.cache_domain1)
        expected_flow_details1 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.tb_params['TG1_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_ip=self.dst_ip_localdns[0], sp=self.sp1, port=53,
                                          multiple_details=True, expected_flow_details=expected_flow_details1))
        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.tb_params['TG1_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_ip=self.dst_ip_localdns[0], sp=self.sp2,
                                          port=53, multiple_details=True, expected_flow_details=expected_flow_details2))

        domains = self.cache_domain1+","+self.cache_domain2
        self.verify_dns_cache_entry(self.sp1, dest_ip=self.domain1_ip, dest_vrf='default', domain=domains)

        self.verify_HTTPS_Traffic(tg=self.src_sess2, domain=self.cache_domain1)
        expected_flow_details4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG3_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG3_DPIP'], dst_ip=self.dst_ip_localdns[1], sp=self.sp1,
                                  port=53, multiple_details=True, expected_flow_details=expected_flow_details4))
        expected_flow_details5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG3_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG3_DPIP'], dst_ip=self.dst_ip_localdns[1], sp=self.sp2,
                                  port=53, multiple_details=True, expected_flow_details=expected_flow_details5))
        self.verify_dns_cache_entry(self.sp1, dest_ip=self.domain1_ip, dest_vrf='default', domain=self.cache_domain1)

        self.verify_HTTPS_Traffic(tg=self.src_sess3, domain=self.cache_domain1)
        expected_flow_details7 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG5_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG5_DPIP'], dst_ip=self.dst_ip_localdns[2], sp=self.sp1,
                                  port=53,
                                  multiple_details=True, expected_flow_details=expected_flow_details7))

        expected_flow_details8 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG5_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG5_DPIP'], dst_ip=self.dst_ip_localdns[2], sp=self.sp2,
                                  port=53,
                                  multiple_details=True, expected_flow_details=expected_flow_details8))

        self.verify_dns_cache_entry(self.sp1, dest_ip=self.domain1_ip, dest_vrf='default', domain=self.cache_domain1)

        self.verify_HTTPS_Traffic(tg=self.src_sess1, domain=self.cache_domain2)
        self.verify_HTTPS_Traffic(tg=self.src_sess2, domain=self.cache_domain2)
        self.verify_HTTPS_Traffic(tg=self.src_sess3, domain=self.cache_domain2)
        self.verify_dns_cache_entry(self.sp1, src_ip=self.tb_params['TG2_DPIP'], src_vrf=",0", dest_ip=self.domain1_ip,
                                    dest_vrf='default', domain=self.cache_domain2)
        self.verify_dns_cache_entry(self.sp1, src_ip=self.tb_params['TG4_DPIP'], src_vrf=",0", dest_ip=self.domain1_ip,
                                    dest_vrf='default', domain=self.cache_domain2)
        self.verify_dns_cache_entry(self.sp1, src_ip=self.tb_params['TG6_DPIP'], src_vrf=",0", dest_ip=self.domain1_ip,
                                    dest_vrf='default', domain=self.cache_domain2)