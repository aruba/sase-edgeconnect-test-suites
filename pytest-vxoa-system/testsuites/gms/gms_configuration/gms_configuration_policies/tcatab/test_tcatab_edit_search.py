import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_search
]
class TestTCAtabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly afte click edit
    author: zzhou
    """
    def init(self):
        self.report = TCATab()
        self.report.vel = self.report.be.el['vxoa_conf_threshold_crossing_alert']
        self.search_column = self.report.vel['table hdr_name']
        
    def test_TCAtabEditSearch(self):
        self.reportEditSearchTemp()
