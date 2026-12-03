import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_create_new
]
class TestAVCAppGroupsCreateNew(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30776: AVC_App Groups_Create new app group on orchetsrator and verify it using show application-group command
    author: jli
    """

    def init(self):
        self.app_group_name = "test_app_group"
        self.application_name = "booking"

    def before(self):
        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

    def test_AVCAppGroupsCreateNew(self):
        self.systemVxoaAvcAppGroupsTemp()
