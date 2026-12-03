import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_17_ipv6_vrf_loopback_orchestration_non_default_seg_dual_stack_region
]
class test_17_ipv6_vrf_loopback_orchestration_non_default_seg_dual_stack_region(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4069:
    Description:
    Check for each region it supports two loopback pools per dnon efault segment (one for IPv4 and one for IPv6)


    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        Both appliances are in test1 region in setup case itself.
        1.Configure IPv6 loopback pool in non default segment, label, default zone and management IP on test1 region
        2.Configure IPv4 loopback pool in non default segment, label, default zone and management IP on test1 region
        3.Verify loopback interface created on appliances accordingly
        4.Send traffic from tg to corresponding loopback interfaces and verify reachability.
        5.Verify flows on both the appliances.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = "Default"
        self.config = {
            "seg": [self.seg, self.seg],
            "zone": ["Default", "Default"],
            "label": ["Voice", "Voice"],
            "ipv": ["ipv4", "ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv4[0]}/{self.mask_ipv4}', f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}' ],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [21300,21301],
            "region": [self.regions[0],self.regions[0]] #test1 and test2
            }

    def test_17_ipv6_vrf_loopback_orchestration_non_default_seg_dual_stack_region(self):
        self.step.genStep('Create 2 loopback orch entries with ipv4 and ipv6 on Default segment (Dual stack)')
        self.create_loopback_orch(self.config)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        self.addIntersegment_DNAT("Default", self.seg, f'{self.loopback_pool_nws_ipv4[0]}/{self.mask_ipv4}',
                                  priority="20001")
        time.sleep(60)
        self.step.genStep('Validate loopback interfaces on appliances')
        self.apps_lo_ipv4 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps) #ipv4 verification
        self.apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=1, sps=self.sps) #ipv6 verification
        self.verify_loopback_reachability(self.tga, self.apps_lo_ipv4[self.sps[0]['name']])
        self.verify_loopback_reachability(self.tgb, self.apps_lo_ipv4[self.sps[1]['name']])
        self.verify_flows(flag="ipv4", also_other_app=True)
        self.addIntersegment_DNAT("Default", self.seg, f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}',
                                  priority="20001")
        self.verify_loopback_reachability(self.tga, self.apps_lo_ipv6[self.sps[0]['name']])
        self.verify_loopback_reachability(self.tgb, self.apps_lo_ipv6[self.sps[1]['name']])
        self.verify_flows(flag="ipv6", also_other_app=True)

    def verify_flows(self,flag="ipv4",also_other_app=None):
        tga_src = self.tga_v4_ip
        tgb_src = self.tgb_v4_ip
        ecva_dst = self.apps_lo_ipv4[self.sps[0]['name']]
        ecvb_dst = self.apps_lo_ipv4[self.sps[1]['name']]
        self.step.genStep('verify flows')
        seg_id = self.get_segment_id(segment=self.seg)
        seg = self.seg + " (" + str(seg_id) + ")"
        zone_id = self.get_zone_id_vrf(segment_name=self.seg, zone_name=self.zone)
        zone = self.zone+ " (" + str(zone_id) + ")"
        expected_flow_details = [
            {'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Protocol',
            'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': "Default (0)"
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Source Zone',
             'value': "Default (0)"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': zone
             }
        ]
        if flag=="ipv6":
            tga_src = self.tga_v6_ip
            tgb_src = self.tgb_v6_ip
            ecva_dst = self.apps_lo_ipv6[self.sps[0]['name']]
            ecvb_dst = self.apps_lo_ipv6[self.sps[1]['name']]
            expected_flow_details[0]['value'] = 'icmpv6'
        assert_true(
            self.verifyFlowDetail(src_ip=tga_src, dst_ip=ecva_dst, port="0", sp=self.sps[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        if also_other_app:
            assert_true(
                self.verifyFlowDetail(src_ip=tgb_src, dst_ip=ecvb_dst, port="0", sp=self.sps[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def clear_config(self):
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")