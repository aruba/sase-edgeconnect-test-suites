import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_13_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remote_host_reachability_inter_vrf
]
class test_13_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remote_host_reachability_inter_vrf(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4065:
    Verify the reachability of the IPv6 loopback address from local and remote host to interfaces in the different non-default segment

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.
    steps:
        1. Apply red segment on both the appliances lan interface.
        2.Configure IPv6 loopback pool in red segment, label, default zone and management IP
        3.Verify loopback interface created on appliances accordingly
        4.Send traffic from local and remote host to interfaces in the different non-default segment verify reachability.
        5.Verify flows on the appliance.
    """
    def init(self):
        #self.seg = self.all_segments[1]
        self.zone = "Default"
        self.config = {
            "seg": [self.all_segments[1]],
            "zone": ["Default"],
            "label": ["Voice"],
            "ipv": ["ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}'],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [21200],
            "region": [self.regions[0]]
            }

    def subiface_init(self, a_seg, b_seg):
        self.interface = "lan0"
        self.sub_interfaces_a = [
            {"phy_interface": self.interface,
             "vrf": a_seg,
             "label": "",
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.sub_interfaces_b = [
            {"phy_interface": self.interface,
             "vrf": b_seg,
             "label": "",
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]

    def test_13_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remote_host_reachability_inter_vrf(self):
        self.applyBIO(sps=self.sps)
        self.subiface_init(self.all_segments[0], self.all_segments[1])
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False,only_vrf_update=True,vrfs=[self.all_segments[1]],
                                           interfaces=[self.interface])
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True,
                                           interfaces=[self.interface], vrfs=[self.all_segments[1]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces_b)

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,only_vrf_update=True,vrfs=[self.all_segments[0]],
                                           interfaces=[self.interface])
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True,
                                           interfaces=[self.interface], vrfs=[self.all_segments[0]], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces_a)

        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1], f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="allow")

        self.step.genStep('Create loopback with default segment, default zone and management IP')
        self.create_loopback_orch(self.config)
        time.sleep(60)
        apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps)
        self.step.genStep('Verify loopback reachability from tgb to appliance b loopback address')
        self.verify_loopback_reachability(self.tgb, apps_lo_ipv6[self.sps[1]['name']])
        self.step.genStep('Verify loopback reachability from tga to appliances B loopback address remote host reachability')
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6[self.sps[1]['name']])
        self.step.genStep('verify flows')
        red_seg_id = self.get_segment_id(segment=self.all_segments[0])
        blue_seg_id = self.get_segment_id(segment=self.all_segments[1])
        red_seg = self.all_segments[0] + " (" + str(red_seg_id) + ")"
        blue_seg = self.all_segments[1] + " (" + str(blue_seg_id) + ")"
        red_zone_id = self.get_zone_id_vrf(segment_name=self.all_segments[0], zone_name=self.zone)
        red_zone = self.zone+ " (" + str(red_zone_id) + ")"
        blue_zone_id = self.get_zone_id_vrf(segment_name=self.all_segments[1], zone_name=self.zone)
        blue_zone = self.zone+ " (" + str(blue_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Protocol',
            'value': 'icmpv6'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': blue_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': blue_seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Source Zone',
             'value': blue_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Flow Dest Zone',
             'value': blue_zone
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tgb_v6_ip, dst_ip=apps_lo_ipv6[self.sps[1]['name']], port="0", sp=self.sps[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        expected_flow_details[1]['value'] = red_seg
        expected_flow_details[3]['value'] = red_zone

        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_v6_ip, dst_ip=apps_lo_ipv6[self.sps[1]['name']], port="0", sp=self.sps[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def  clear_config(self):
        self.subiface_init("Default", "Default")
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False,only_vrf_update=True,vrfs=["Default"],
                                           interfaces=[self.interface])
        self.update_deployment_profile_vrf(sp=self.sps[1], only_vrf_update=True,
                                           interfaces=[self.interface], vrfs=["Default"], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces_b)

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,only_vrf_update=True,vrfs=["Default"],
                                           interfaces=[self.interface])
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True,
                                           interfaces=[self.interface], vrfs=["Default"], sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces_a)

        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="deny")
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])