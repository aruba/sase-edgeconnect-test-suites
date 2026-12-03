import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_search
]
class TestConfAdminDistanceSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    Verify the search function works well in the 'Admin Distance' page
    author: llei
    """
    def init(self):
        self.page = ConfAdminDistance()
        self.search_columns = [self.page.el['table type']]

    def test_ConfAdminDistanceSearch(self):
        self.vxoaTableSearchTemp()

        

