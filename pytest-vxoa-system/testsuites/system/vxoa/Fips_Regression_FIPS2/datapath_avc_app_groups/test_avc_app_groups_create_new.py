import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_FIPS2,
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_avc_app_groups_create_new_FIPS2
]
class TestAVCAppGroupsCreateNewFIPS2(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30776: AVC_App Groups_Create new app group on orchetsrator and verify it using show application-group command
    author: jli
    """

    def init(self):
        self.app_group_name = "test_app_group"
        self.application_name = "booking"
        self.skip_errors = True

    def before(self):
        self.createAppGroups()
        self.verifyUserDefinitionAppGroups()

    def test_avc_app_groups_create_new_FIPS2(self):
        self.systemVxoaAvcAppGroupsTemp()
