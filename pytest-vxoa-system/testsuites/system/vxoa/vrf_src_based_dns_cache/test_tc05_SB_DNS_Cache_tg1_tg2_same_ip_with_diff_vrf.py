import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_learn_src_based_dns_cache,
    pytest.mark.test_tc05_SB_DNS_Cache_tg1_tg2_same_ip_with_diff_vrf
]
class TestVrfSBDnsCacheTg1Tg2SameIpWithDiffVrf(SystemVxoaVrfSrcBasedDNSCacheTemp, TestCase):
    """
    VXOA--59065: Testcase to verify that TG1 and TG2 have same IP but in different VRF accessing domain1 and domain2
    respectively will result flows with correct application names
    author: mchavda
    """

    def init(self):
        self.interfaces = self.apply_vrf_interface
        self.vrfs = ["blue", "red", "green"]
        self.zones = ["Default", "Default","Default"]
        self.get_all_seg_ids()

    def test_tc05_SB_DNS_Cache_tg1_tg2_same_ip_with_diff_vrf(self):
        self.add_custom_domain_app(self.appname1, self.cache_domain1)
        self.add_custom_domain_app(self.appname2, self.cache_domain2)
        time.sleep(65)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)
        self.update_deployment_profile(self.sp1, all_update=False, ip_update=True, ips=[(lab_credentials.get('ip_1767'))],
                                       interfaces=['lan1'])
        self.change_tg_intf_ip(self.src_sess2, self.tb_params['TG1_DP_IF'], self.tb_params['TG1_DPIP'], (lab_credentials.get('ip_1767')))

        self.flush_dns_Cache(sp=self.sp1)
        time.sleep(60)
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

        if self.beyond952:
            expected_flow_details3 = [
                {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
                 'value': self.tb_params['TG1_DPIP']},
                {'section': 'AVC/DNS', 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.cache_domain1},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
                 'value': 'blue ({})'.format(self.blue_seg_id)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
                 'value': 'Default ({})'.format(self.default_seg_id)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
                 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
                 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
                 'value': "{} ({})".format(self.appname1, self.snoop4)}]
        else:
            expected_flow_details3 = [
                {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.tb_params['TG1_DPIP']},
                {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain', 'value': "{} ({})".format(self.cache_domain1, self.snoop1)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': 'blue ({})'.format(self.blue_seg_id)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': 'Default ({})'.format(self.default_seg_id)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "{} ({})".format(self.appname1, self.snoop4)}]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_domain=self.cache_domain1, sp=self.sp1,
                                          port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details3,
                                          ended_flow=True, end_time='5m'))

        self.verify_dns_cache_entry(self.sp1, dest_ip=self.domain1_ip, dest_vrf='default', domain=self.cache_domain1)

        self.verify_HTTPS_Traffic(tg=self.src_sess2, domain=self.cache_domain2)
        expected_flow_details4 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG1_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_ip=self.dst_ip_localdns[1], sp=self.sp1,
                                  port=53, multiple_details=True, expected_flow_details=expected_flow_details4))
        expected_flow_details5 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
             'value': self.tb_params['TG1_DPIP']},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.dst_ip_localdns[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application', 'value': "Dns (%s)" % self.app_snoop}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_ip=self.dst_ip_localdns[1], sp=self.sp2,
                                  port=53, multiple_details=True, expected_flow_details=expected_flow_details5))

        if self.beyond952:
            expected_flow_details6 = [
                {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
                 'value': self.tb_params['TG1_DPIP']},
                {'section': 'AVC/DNS', 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.cache_domain2},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
                 'value': 'red ({})'.format(self.red_seg_id)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
                 'value': 'Default ({})'.format(self.default_seg_id)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
                 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
                 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
                 'value': "{} ({})".format(self.appname2, self.snoop4)}]
        else:
            expected_flow_details6 = [
                {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP',
                 'value': self.tb_params['TG1_DPIP']},
                {'section': 'AVC/DNS', 'sub_section': 'DNS', 'flow_field': 'First Packet Dst Domain',
                 'value': "{} ({})".format(self.cache_domain2, self.snoop1)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
                 'value': 'red ({})'.format(self.red_seg_id)},
                {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
                 'value': 'Default ({})'.format(self.default_seg_id)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.tunnel_name[2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
                 'value': "{} ({})".format(self.appname2, self.snoop4)}]
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TG1_DPIP'], dst_domain=self.cache_domain2, sp=self.sp1,
                                          port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details6,
                                          ended_flow=True, end_time='5m'))
        self.verify_dns_cache_entry(self.sp1, src_ip=self.tb_params['TG1_DPIP'], src_vrf=",0", dest_ip=self.domain1_ip,
                                    dest_vrf='default', domain=self.cache_domain2)

    def after(self):
        self.update_deployment_profile(self.sp1, all_update=False, ip_update=True, ips=[(lab_credentials.get('ip_1771'))],
                                       interfaces=['lan1'])
        self.delete_custom_domain_app(self.appname1, self.cache_domain1)
        self.delete_custom_domain_app(self.appname2, self.cache_domain2)
        self.reset_tg_intf_ip(self.src_sess2, self.tb_params['TG1_DP_IF'])