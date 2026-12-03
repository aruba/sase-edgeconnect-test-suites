import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrDefView
]
class Test_AppMaintBrDefView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Sel-639: Verify default view of backup and restore is right.
    author: bdong
    """
    def init(self):
        self.page = BackupRestore()
        self.exp_btn_status = {self.page.el['button def_backup']:False, self.page.el['button def_restore']:False, 
                                self.page.el['button def_download']:False, self.page.el['button def_upload']:True}
        br_ctn_sec = self.page.be.icon(attr=self.page.el['icon br_container']).xpath
        self.el_section = br_ctn_sec
        self.title_section = br_ctn_sec
        
    def el_is_displayed(self):
        self.step.genStep('Verify file name checkbox is displayed and enabled.')
        ipb_fn = self.page.be.inputbox(ui_name=self.page.el['inputbox file_name'])
        assert_true(ipb_fn.is_displayed() and ipb_fn.is_enabled())
        
    def test_AppMaintBrDefView(self):
        self.vxoaDefaultViewTemp()
