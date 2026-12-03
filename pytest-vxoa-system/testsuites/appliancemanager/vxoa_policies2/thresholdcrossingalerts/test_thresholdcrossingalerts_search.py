import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_search
]
class TestThresholdCrossingAlertsSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the search function works well in the 'Threshold Crossing Alerts' page
    author: llei
    """
    def init(self):
        self.page = Thresholdcrossingalerts()
        self.search_columns = [self.page.el['table hdr_name']]
    
    def test_thresholdcrossingalerts_search(self):
        self.vxoaTableSearchTemp()
