import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.routes,
    pytest.mark.test_conf_routes_search
]
class TestRoutesSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the search function works well in the 'routes' page
    author: llei
    """
    def init(self):
        self.page = ConfRoutes()
        self.tables = [self.page.mgmt_tb]
        self.search_columns = [self.page.el['table hdr_mgmt_subnet']]
    
    def test_routesSearch(self):
        self.vxoaTableSearchTemp()
