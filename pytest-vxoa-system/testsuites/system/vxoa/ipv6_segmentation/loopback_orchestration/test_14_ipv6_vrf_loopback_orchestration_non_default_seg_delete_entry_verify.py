import re
import time

import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_14_ipv6_vrf_loopback_orchestration_non_default_seg_delete_entry_verify
]
class test_14_ipv6_vrf_loopback_orchestration_non_default_seg_delete_entry_verify(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4066:
    Description:Delete the loopback orchestration and verify that loopback interfaces on all the appliances are deleted on non deafult segment

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        1.Configure IPv6 loopback pool in non default segment, label, default zone and management IP
        2.Verify loopback interface created on appliances accordingly
        4.Delete the loopback orchestration entry
        5.Verify the loopback interface on appliance is deleted.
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

    def test_14_ipv6_vrf_loopback_orchestration_non_default_seg_delete_entry_verify(self):
        self.step.genStep('Create loopback with default segment, default zone and management IP')
        self.create_loopback_orch(self.config)
        self.addIntersegment_DNAT("Default", self.seg, f'{self.loopback_pool_nws_ipv6[1]}/{self.mask_ipv6}',
                                  priority="20001")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="allow")
        time.sleep(60)
        apps_lo_ipv6 = self.verify_loopback_interfaces(self.config, index=0, sps=self.sps)
        self.step.genStep('Verify loopback reachability from tgs to appliances')
        self.verify_loopback_reachability(self.tga, apps_lo_ipv6[self.sps[0]['name']])
        self.verify_loopback_reachability(self.tgb, apps_lo_ipv6[self.sps[1]['name']])
        self.step.genStep("Delete loopback orchestration entries")
        self.delete_loopback_orchestration()
        self.step.genStep("wait for 90 sec to let appliances to delete loopback interfaces")
        time.sleep(100)
        self.step.genStep("Verify if loopback interfaces are deleted on appliances or not")
        for sp in self.sps:
            self.step.genInfo("Verifying loopback interface in %s" % sp['name'])
            loopback_configured_data = applianceGetBySp(RestURL.LOOPBACK, sp)
            self.step.genInfo(f"Configured loopback data: {loopback_configured_data}")
            assert_true(loopback_configured_data == {}, f"loopback interfaces are not deleted from appliance {sp['name']}")

    def clear_config(self):
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone=self.zone, src_segment="Default",
                                   dst_segment=self.seg, action="deny")
        self.deleteIntersegment_DNAT(segment="Default")