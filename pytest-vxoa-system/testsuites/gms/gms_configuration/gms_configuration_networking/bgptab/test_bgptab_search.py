import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_search
]
class TestBgpTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: zzhou
    """
    def init(self):
        self.report = BgpTab()

    def test_BgpTabSearch(self):
        self.reportSearchTemp()
