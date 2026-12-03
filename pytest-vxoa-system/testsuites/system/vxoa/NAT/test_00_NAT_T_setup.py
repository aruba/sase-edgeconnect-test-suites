import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_t_new_temp import *


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_T,
    pytest.mark.test_00_NAT_T_setup
]
class Test00NATTSetup(SystemVxoaNewNatTTemp):
    """
    NAT-T setup
    Description:Config labels and remove BIOo
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Remove the default Overlay Association then delete overlay.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']

        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                "wan0"], labels=[self.dep_labels[0]])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, label_update=True, interfaces=[
                "wan0"], labels=[self.dep_labels[0]])

    def test_00_NAT_T_setup(self):
        self.step.genStep('Delete  BIO')
        self.removeBIO()

    def tearDown(self):
        pass
