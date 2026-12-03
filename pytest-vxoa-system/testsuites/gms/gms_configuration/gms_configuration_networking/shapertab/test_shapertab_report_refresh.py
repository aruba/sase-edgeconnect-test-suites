import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_report_refresh
]
class TestShaperTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()

    def config(self):
        settings = [None,genRandomChar('alphabet', 8),random.randint(1,10),random.randint(0,100),random.randint(0,10000),random.randint(1,100),random.randint(0,1000), random.randint(0,4000000000)]
        self.tg.tb.set(row=1, value=settings)
        
    def test_shaperTabRefresh(self):
        self.reportRefreshTemp()
