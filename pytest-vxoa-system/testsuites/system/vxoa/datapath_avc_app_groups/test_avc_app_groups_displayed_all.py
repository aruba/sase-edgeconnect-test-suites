import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_groups,
    pytest.mark.test_avc_app_groups_displayed_all
]
class TestAVCAppGroupsDisplayedAll(SystemVxoaAvcAppGroupsTemp,TestCase):
    """
    VXOA-30731: AVC_App Groups_Verify that all the application groups are displayed in "show application-group" command
    author: jli
    """

    def init(self):
        pass

    def test_AVCAppGroupsDisplayedAll(self):
        self.systemVxoaAvcAppGroupsTemp()
