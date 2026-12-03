import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelsTabSearch
]
class TestTunnelsTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.search_column = self.report.el['table tunnel_name']
    
    def test_TunnelsTabSearch(self):
        self.reportSearchTemp()
