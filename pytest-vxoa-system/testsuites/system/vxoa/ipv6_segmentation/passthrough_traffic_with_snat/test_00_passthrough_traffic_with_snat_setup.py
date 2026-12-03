import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_passthrough,
    pytest.mark.test_00_passthrough_traffic_with_snat_setup
]
class Test_00_passthrough_traffic_with_snat_setup(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:
    Description:setup for IPv6 Segmentation..
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1.  Add Segments.

    """

    def setUp(self):
        self.init()
        self.segments=['ADMIN','CLIENT']

    def test_00_passthrough_traffic_with_snat_setup(self):
        self.step.genStep('Delete segments and BIO')
        self.enable_vrf()
        self.add_segments(segments=self.segments)

    def tearDown(self):
        pass