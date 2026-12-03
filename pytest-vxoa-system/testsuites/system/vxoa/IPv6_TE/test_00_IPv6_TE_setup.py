import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.system_test_vxoa_IPv6_TE,
    pytest.mark.test_00_IPv6_TE_setup
]
class Test00IPv6TESetup(SystemVxoaDHCPv6Temp,TestCase):
    """
    TE-937 setup
    Description: Dsbale Segmentation/VRF, remove BIO and Zones.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1. Remove the default Overaly Association then delete overlay.
        2. Disable the segmentation.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']

        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])


    def test_00_ipv6_te_setup(self):
        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.removeBIO()
        self.remove_zones()
        self.zones_eeenable()


    def tearDown(self):
        pass   