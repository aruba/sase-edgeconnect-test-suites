import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaDefaultView,
    pytest.mark.sanity_test
]

class TestUmaDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of User Menu Access.
    author: bdong
    """
    def init(self):
        self.report = Uma()
        self.exp_btn_status = {self.report.el['button def_add']:True,self.report.el['button def_edit']:False,self.report.el['button def_del']:False,
                               self.report.el['button def_add_user']:False,self.report.el['button def_save']:False,self.report.el['button def_cancel']:False,
                               self.report.el['button def_close']:True}
        time.sleep(15)
       
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon main_dialog'], attr_partial=False).xpath
    
    def after(self):
        self.report.be.icon(attr=self.report.el['icon close'], ignore_hidden=True).click()
    
    def test_UmaDefaultView(self):
        self.reportDefaultViewTemp()
