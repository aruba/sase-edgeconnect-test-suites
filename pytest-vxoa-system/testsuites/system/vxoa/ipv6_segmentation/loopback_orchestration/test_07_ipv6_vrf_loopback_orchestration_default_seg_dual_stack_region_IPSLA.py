import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_07_ipv6_vrf_loopback_orchestration_default_seg_dual_stack_region_IPSLA
]
class test_07_ipv6_vrf_loopback_orchestration_default_seg_dual_stack_region_IPSLA(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4324:
    Description:
    Configure same label for loopback pool for IPv4 and IPv6 and create IPSLA check its state

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        Both appliances are in test1 region in setup case itself.
        1.Configure IPv6 loopback pool in default segment, label, default zone and management IP on test1 region
        2.Configure IPv4 loopback pool in default segment, label, default zone and management IP on test1 region
        3.Verify loopback interface created on appliances accordingly
        4.Create IPSLA rule and verify its state for both ipv4 and ipv6
    """
    def init(self):
        self.seg = "Default"
        self.zone = "Default"
        self.config = {
            "seg": ["Default", "Default"],
            "zone": ["Default", "Default"],
            "label": ["Voice", "Voice"],
            "ipv": ["ipv4", "ipv6"],
            "ip_pool": [f'{self.loopback_pool_nws_ipv4[0]}/{self.mask_ipv4}', f'{self.loopback_pool_nws_ipv6[0]}/{self.mask_ipv6}' ],
            "mgmt_ip": False, #true is failing.. bad request ---> not supported in ipv6 loopback orchestartion.
            "lb_iface_id": [20000,20001],
            "region": [self.regions[0],self.regions[0]] #test1 and test2
            }

    def test_07_ipv6_vrf_loopback_orchestration_default_seg_dual_stack_region_IPSLA(self):
        self.step.genStep('Create 2 loopback orch entries with ipv4 and ipv6 on Default segment (Dual stack)')
        self.create_loopback_orch(self.config)
        self.step.genStep('')
        apps_lo_ipv4 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps) #ipv4 verification
        apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=1, sps=self.sps) #ipv6 verification
        self.verify_loopback_reachability(self.tga, apps_lo_ipv4[self.sps[0]['name']])
        self.mgr_monitor = "MGR_ip-monitor_14"
        self.opr_monitor = "OPR_ip-monitor_15"
        self.create_ipsla_rule(apps_lo_ipv4[self.sps[0]['name']])
        self.checkIPSLAStateUp(self.mgr_monitor)
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6[self.sps[0]['name']])
        self.mgr_monitor = "MGR_ip-monitor_16"
        self.opr_monitor = "OPR_ip-monitor_17"
        self.create_ipsla_rule(apps_lo_ipv6[self.sps[0]['name']])
        self.checkIPSLAStateUp(self.mgr_monitor)
    def clear_config(self):
        self.mgr_monitor = "MGR_ip-monitor_14"
        self.opr_monitor = "OPR_ip-monitor_15"
        self.deleteIPSLARule()
        self.mgr_monitor = "MGR_ip-monitor_16"
        self.opr_monitor = "OPR_ip-monitor_17"
        self.deleteIPSLARule()