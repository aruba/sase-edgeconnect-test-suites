import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_18_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region_IPSLA
]
class test_18_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region_IPSLA(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-7267:
    Description:
    Configure same IPv6 loopback address multiple segs pools and check if they are assigned to appliances. Use them in IPSLA rules and verify that monitors come up

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        Both appliances are in test1 region in setup case itself.
        1.Configure IPv6 loopback pool in default segment, Voice label, default zone and management IP on test1 region
        2.Configure IPv6 loopback pool in non default segment, Data label, default zone and management IP on test1 region
        3.Verify loopback interface created on appliances accordingly
        4.Create IPSLA rule for both and verify IPSLA state.
    """
    def init(self):
        self.seg = self.all_segments[0]
        self.zone = "Default"
        self.config = {
            "seg": ["Default", self.all_segments[0]],
            "zone": ["Default", "Default"],
            "label": ["Voice", "Voice"],
            "ipv": ["ipv6", "ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}', f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}' ],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [20000,20001],
            "region": [self.regions[0],self.regions[0]] #test1 and test2
            }

    def test_18_ipv6_vrf_loopback_orchestration_same_pool_multiple_segs_region_IPSLA(self):
        self.step.genStep('Create 2 loopback orch entries with ipv4 and ipv6 on Default segment (Dual stack)')
        self.create_loopback_orch(self.config)
        self.step.genStep('')
        apps_lo_ipv6_default_seg = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps) #ipv6 verification
        apps_lo_ipv6_seg = self.verify_loopback_interfaces(self.config, index=1, sps=self.sps) #ipv6 verification
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6_default_seg[self.sps[0]['name']])
        self.mgr_monitor = "MGR_ip-monitor_16"
        self.opr_monitor = "OPR_ip-monitor_17"
        self.create_ipsla_rule(apps_lo_ipv6_default_seg[self.sps[0]['name']])
        self.checkIPSLAStateUp(self.mgr_monitor)

        self.addIntersegment_DNAT("Default", self.all_segments[0], f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6_seg[self.sps[0]['name']])
        self.mgr_monitor = "MGR_ip-monitor_18"
        self.opr_monitor = "OPR_ip-monitor_19"
        self.create_ipsla_rule(apps_lo_ipv6_seg[self.sps[0]['name']])
        self.checkIPSLAStateUp(self.mgr_monitor)


    def clear_config(self):
        self.mgr_monitor = "MGR_ip-monitor_16"
        self.opr_monitor = "OPR_ip-monitor_17"
        self.deleteIPSLARule()
        self.mgr_monitor = "MGR_ip-monitor_18"
        self.opr_monitor = "OPR_ip-monitor_19"
        self.deleteIPSLARule()
