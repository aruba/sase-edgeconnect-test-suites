import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_ipf,
    pytest.mark.test_00_ipv6_segmentation_ipf_setup
]
class Test_00_ipv6_segmentation_ipf_setup(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:
    Description:setup for IPv6 Segmentation..
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1. Delete/Add Segments..
        2. Clear BIO's.
        3. Delete Zones.

    """

    def setUp(self):
        self.init()
        self.segments=['ADMIN','CLIENT']

    def test_00_ipv6_segmentation_ipf_setup(self):
        self.step.genStep('Delete segments and BIO')
        self.remove_zones()
        self.create_zones()
        self.delete_segments()
        self.enable_vrf()
        self.add_segments(segments=self.segments)


    def create_zones(self):
        self.nextId_data = {
            "nextId": 1
        }
        postGmsRestSession(GmsRestURL.ZONES_NEXT_ID, self.nextId_data)
        zone_data = {
            "1": {"name": "Red"},
            "2": {"name": "Green"}}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        time.sleep(120)

    def tearDown(self):
        pass