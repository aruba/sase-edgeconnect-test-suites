import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_16_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remove_add_app
]
class test_16_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remove_add_app(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4068:- On non default segment
    Remove appliance from orchestrator and associated loopback should go to deleted state
    Re add the appliance and check if the original loopback IP is restored

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        1.Configure IPv6 loopback pool in non default segment, label, default zone and management IP
        2.Verify loopback interface created on applianceA
        3.Remove appliance A from GMS and validate no loopback IP is configured, it should be removed
        4.Re add appliance A to GMS and validate the original loopback IP is restored
        3.Send traffic from tg to corresponding loopback interface and verify reachability.
        4.Verify flows on appliance A.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = "Default"
        self.config = {
            "seg": [self.all_segments[0]],
            "zone": ["Default"],
            "label": ["Voice"],
            "ipv": ["ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}'],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [21300],
            "region": [self.regions[0]]
            }
    def test_16_ipv6_vrf_loopback_orchestration_non_default_seg_default_zone_remove_add_app(self):
        self.step.genStep('Create loopback with default segment, default zone and management IP')
        self.create_loopback_orch(self.config)
        self.addIntersegment_DNAT("Default", self.all_segments[0], f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps)
        self.step.genStep('remove appliace from GMS')
        self.remove_app_from_gms(self.sps[0])
        time.sleep(90)
        self.step.genInfo("Verifying loopback interface in %s" % self.sps[0]['name'])
        loopback_configured_data = applianceGetBySp(RestURL.LOOPBACK, self.sps[0])
        self.step.genInfo(f"Configured loopback data: {loopback_configured_data}")
        assert_true(loopback_configured_data == {}, f"loopback interfaces are not deleted from appliance {self.sps[0]['name']}")

        self.step.genStep('Re add the appliance to gms')
        self.re_add_app_to_gms()
        sp_reg = {self.sps[0]['name']: self.regions[0], self.sps[1]['name']: self.regions[0]}
        self.assignRegions(sp_reg)
        time.sleep(90)
        apps_lo_ipv6_new = self.verify_loopback_interfaces(self.config, index=0, sps=[self.sps[0]])
        assert_true(apps_lo_ipv6[self.sps[0]["name"]] == apps_lo_ipv6_new[self.sps[0]["name"]], f"loopback IP is not restored to original IP on appliance {self.sps[0]['name']}")

        self.step.genStep('Verify loopback reachability from tgs to appliances')
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6[self.sps[0]['name']])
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
            self.verifyFlowDetail(src_ip=self.tga_v6_ip, dst_ip=apps_lo_ipv6[self.sps[0]['name']], port="0", sp=self.sps[0],
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

    def clear_config(self):
        self.re_add_app_to_gms()
        sp_reg = {self.sps[0]['name']: self.regions[0], self.sps[1]['name']: self.regions[0]}
        self.assignRegions(sp_reg)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")