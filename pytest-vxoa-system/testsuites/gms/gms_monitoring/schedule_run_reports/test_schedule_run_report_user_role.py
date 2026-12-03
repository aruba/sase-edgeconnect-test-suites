import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_user_role,
    pytest.mark.userrole
]
class TestReportUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Report Configuration
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.tabnav = TabNav()
        self.rct = ReportConfTab()
        self.init_el = self.rct.be.el['initialization']
        self.common_el = self.rct.be.el['common_element']
        self.orig_data = None
        self.report_name = genRandomChar('alphabet', 8)
    
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.menu.open(self.rct.menu_nav[0],self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        if self.orig_data == None:
            self.orig_data = self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_tc_bw']).value
        self.step.genStep("Change settings.")
        flows_ele = self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_tc_bw'])
        flows_val = flows_ele.value
        flows_ele.click(1)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can save the settings." % self.rct.be.el['gms_user_management']['text role_net_mgmt'])
            assert_true(self.rct.be.text(ui_name=self.rct.el['text save_msg']  % self.report_name).is_displayed())
            self.rct.waitWaitingDialogInvisiable()
            assert_equal(not flows_val,self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_tc_bw']).value)
        else:
            self.step.genStep("Verify that the '%s' user can not save the settings." % self.rct.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.rct.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            Logout().logout()

    def test_reportUserRole(self):
        assert_true(Login().login())
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.step.genStep("Create a new report.")
        self.rct.createReport(self.report_name)
        Logout().logout()
        self.step.genStep("Login GMS via '%s' user." % self.rct.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.rct.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            target = self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_tc_bw'])
            if target.value != self.orig_data:
                target.set(self.orig_data)
                self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
                self.rct.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
