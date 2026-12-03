import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_15_ipv6_vrf_loopback_orchestration_non_default_seg_move_region
]
class test_15_ipv6_vrf_loopback_orchestration_non_default_seg_move_region(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4067:
    Description: on non default segment:
    Regional loopback - Move appliance from one region to another loopback is retired and deleted
    Move back appliance to the original region and make sure the original loopback IP is restored


    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        Both appliances are in test1 region in setup case itself.
        1.Configure IPv6 loopback pool in non default segment, label, default zone and management IP on 2 regions (test1 to test2 regions)
        2.Verify loopback interface created on appliances accordingly
        3.Move one of the appliances from test1 to test2 region
        4.Verify loopback interface is shifted its IP to other loopback pool.
        5.Move back to original region and verify original loopback IP is restored
        3.Send traffic from tg to corresponding loopback interfaces and verify reachability.
        4.Verify flows on both the appliances.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = "Default"
        self.config = {
            "seg": [self.seg, self.seg],
            "zone": ["Default", "Default"],
            "label": ["Voice", "Voice"],
            "ipv": ["ipv6", "ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}', f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}' ],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [21300,21301],
            "region": self.regions[:2] #test1 and test2
            }

    def test_15_ipv6_vrf_loopback_orchestration_non_default_seg_move_region(self):
        self.step.genStep('Create 2 loopback orch entries with 2 regions on non default segment')
        self.create_loopback_orch(self.config)
        self.addIntersegment_DNAT("Default", self.seg, f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        self.apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps)
        self.step.genStep(f"move appliance {self.sps[0]['name']} to another region")
        sp_reg = {self.sps[0]['name']: self.regions[1]}
        self.assignRegions(sp_reg)
        self.step.genInfo("wait for 90 sec for orchestration")
        time.sleep(90)
        self.step.genStep(f"Verify loopback interface is obtained IP from {self.regions[1]} pool for {self.sps[0]['name']}")
        self.apps_lo_ipv6_new = self.verify_loopback_interfaces(self.config, index=1, sps=[self.sps[0]])
        self.verify_loopback_reachability(self.tga, self.apps_lo_ipv6_new[self.sps[0]['name']])
        self.verify_flows(self.apps_lo_ipv6_new)
        self.step.genStep("move back appliance to original region")
        sp_reg = {self.sps[0]['name']: self.regions[0]}
        self.assignRegions(sp_reg)
        self.addIntersegment_DNAT("Default", self.seg, f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}',
                                  priority="20001")
        self.step.genInfo("wait for 90 sec for orchestration")
        time.sleep(90)
        self.step.genStep(f'verify loopback interface is moved back with original IP on region {self.regions[0]}')
        app_lo_restored_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=[self.sps[0]])
        assert_equal(app_lo_restored_ipv6[self.sps[0]['name']], self.apps_lo_ipv6[self.sps[0]['name']], f"loopback interface is not restored with original IP on appliance {self.sps[0]['name']}")

        self.verify_loopback_reachability(self.tga, self.apps_lo_ipv6[self.sps[0]['name']])
        self.verify_loopback_reachability(self.tgb, self.apps_lo_ipv6[self.sps[1]['name']])
        self.verify_flows(self.apps_lo_ipv6, also_other_app=True)

    def verify_flows(self,ips,also_other_app=None):
        self.step.genStep('verify flows')
        seg_id = self.get_segment_id(segment=self.seg)
        seg = self.seg + " (" + str(seg_id) + ")"
        zone_id = self.get_zone_id_vrf(segment_name=self.seg, zone_name=self.zone)
        zone = self.zone+ " (" + str(zone_id) + ")"
        expected_flow_details = [
            {'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Protocol',
            'value': 'icmpv6'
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
        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_v6_ip, dst_ip=ips[self.sps[0]['name']], port="0", sp=self.sps[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        if also_other_app:
            assert_true(
                self.verifyFlowDetail(src_ip=self.tgb_v6_ip, dst_ip=ips[self.sps[1]['name']], port="0", sp=self.sps[1],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))


    def clear_config(self):
        sp_reg = {self.sps[0]['name']: self.regions[0], self.sps[1]['name']: self.regions[0]}
        self.assignRegions(sp_reg)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")