import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.diskmgmt,
    pytest.mark.test_diskmgmt_default_view
]
class TestDiskManagememtDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Disk Managememt page
    author: rwei
    """
    def init(self):
        self.page = DiskMgmt()
        self.exp_btn_status = {self.page.el['button def_remove']:False,self.page.el['button def_insert']:False}
    
    def test_DiskManagememtDefaultView(self):
        self.vxoaDefaultViewTemp()
