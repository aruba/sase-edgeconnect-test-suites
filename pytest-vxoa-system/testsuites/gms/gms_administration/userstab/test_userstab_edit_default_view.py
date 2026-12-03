import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_edit_default_view
]
class TestUsersTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Users"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = UsersTab()
        self.report.vel = self.report.be.el['vxoa_admin_users']
        self.dialog_title = "%s - %s" % (self.report.vel['text user_accounts'], self.app_name)
        self.title = self.report.vel['text user_accounts']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
    
    def verifyTable(self):
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text active_sessions'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table as_').values())
        self.report.vtb = self.report.tb(table=self.report.vel['text active_sessions'])
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text user_accounts'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table ua_').values())
        self.report.vtb = self.report.tb(table=self.edit_section)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
    def test_UsersTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
