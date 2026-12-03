import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_loopback_orch_temp import SystemVxoaIPv6SegmentationLoopbackOrchTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_loopback_orchestration,
    pytest.mark.test_99_ipv6_vrf_loopback_orchestration_teardown
]
class test_99_ipv6_vrf_loopback_orchestration_teardown(SystemVxoaIPv6SegmentationLoopbackOrchTemp,TestCase):
    """
    SPATMN-4070:
    Description:Teardown for IPv6 VRF loopback orchestration

    Supported Version:<redacted-ip>+
    Features: ipv6, loopback orchestration.
    testbed: sqa_auto24

    author: ddaneswari.

    steps:
        1. Delete loopback orchestration
        2. Remove BIOs.
        3. remove Zones
        4. Unassign regions.
        5. Remove regions
        6. Delete segments and disable VRF
    """

    def test_99_ipv6_vrf_loopback_orchestration_teardown(self):
        self.step.genStep('Delete loopback orchestration entries')
        self.delete_loopback_orchestration()
        self.step.genStep("remove BIOs")
        self.removeBIO()
        self.step.genStep("Delete added zones")
        self.delete_zones()
        self.step.genStep("Unassign regions and delete regions")
        self.unassignRegions()
        self.removeRegions(self.regions)
        self.step.genStep("Delete added segments")
        self.delete_segments()
        self.step.genStep("Disable segmentation")
        self.disable_vrf()

    def tearDown(self):
        pass