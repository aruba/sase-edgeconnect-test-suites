import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.service_group,
    pytest.mark.test_zz_vrf_acl_group_teardown
]
class TestVrfAclGroupTeardown(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61478: Testcase to clear vrf configuration for acl group
    Author: mchavda
    Category/group: acl_group, address_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Test steps:
    1. Delete segments(blue, red)
    2. Remove apply overlay
    3. Delete overlay
    """

    def test_zz_vrf_acl_group_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
