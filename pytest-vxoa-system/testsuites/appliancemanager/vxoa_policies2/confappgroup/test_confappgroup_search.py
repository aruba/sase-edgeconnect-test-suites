import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.confappgroup,
    pytest.mark.test_confappgroup_search,
    pytest.mark.skip()
]
class TestConfAppGroupSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    Verify the function of "Search" field
    author: jlin
    """
    def init(self):
        self.page = ConfAppGroup()
        self.search_columns = [self.page.el['table hdr_apps']]
    
    def test_confappgroup_search(self):
        self.vxoaTableSearchTemp()
