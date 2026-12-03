import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.test_disktab_default_view,
    pytest.mark.sanity_test
]
class TestDiskTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of the disks tab.
    author: rwei
    """
    def init(self):
        self.report = DiskTab()
        self.exp_btn_status = {self.report.el['button def_export']:True, self.report.el['button def_refresh']:True}
        
    def test_diskTabDefaultView(self):
        self.reportDefaultViewTemp()
