import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.test_disktab_edit_default_view
]
class TestDiskTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in Disk tab.
    author: rwei
    """
    def init(self):
        self.report = DiskTab()
        self.report.vel = self.report.be.el['vxoa_maintenance_diskmgmt']
        self.exp_btn_status = {self.report.vel['button def_remove']:False, self.report.vel['button def_insert']:False}
        
    def verifyApplyCancelButtons(self):
        pass
        
    def test_DiskTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
