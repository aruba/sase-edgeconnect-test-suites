import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_select_appliances
]
class TestReportSelectAppliances(unittest.TestCase):
    """
    Verify correct appliances are selected in "Appliances in Report" when clicking button "Use Tree Selection"
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        self.tabnav = TabNav()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.tree = DynaTree()
        self.tree.disselect(self.tree.el['link tree_root'])
        self.apps = self.tree.getAppliances()
        self.newreport = genRandomChar('alphabet', 8)
        self.savemsg = self.rct.el['text save_msg'] % self.newreport
        self.rct.createReport(self.newreport)
            
    def test_reportSelectAppliances(self):
        exp_app = []
        self.step.genStep("Verify correct appliances are selected in textbox when selecting them one by one")
        for app in self.apps:
            self.step.genStep("Select appliance: %s" % app)
            self.tree.select(app)
            self.rct.be.button(ui_name=self.rct.el['button def_use_tree_sel']).click(1)#Use Tree Selection
            assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
            assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
            self.rct.be.button(ui_name=self.rct.el['button def_save']).click()#Save
            #assert_true(self.rct.elementSavedMsg(self.savemsg))
            Sel().refresh()
            time.sleep(6)
            self.rct.currentReport(self.newreport)
            assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
            assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
            sel_app = self.rct.getSelectedAppliances()
            temp_app = re.split(r'\s*\(|\)', app)
            exp_app.append("%s(%s)" % (temp_app[1], temp_app[0]))
            self.step.genInfo("Selected appliances: %s, Expected appliances: %s" % (sel_app, exp_app))
            assert_equal(sorted(sel_app), sorted(exp_app))
        
        self.step.genStep("Verify correct appliances are selected in textbox when deselecting them one by one")
        for app in self.apps:
            self.step.genStep("Deselect appliance: %s" % app)
            self.tree.disselect(app)
            self.rct.be.button(ui_name=self.rct.el['button def_use_tree_sel']).click(1)#Select appliances from tree
            assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
            assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
            self.rct.be.button(ui_name=self.rct.el['button def_save']).click()#Save
            #assert_true(self.rct.elementSavedMsg(self.savemsg))
            Sel().refresh()
            time.sleep(6)
            self.rct.currentReport(self.newreport)
            assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
            assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
            sel_app = self.rct.getSelectedAppliances()
            temp_app = re.split(r'\s*\(|\)', app)
            exp_app.remove("%s(%s)" % (temp_app[1], temp_app[0]))
            if not exp_app:
                exp_app = ["%s(%s)" % (re.split(r'\s*\(|\)', x)[1], re.split(r'\s*\(|\)', x)[0]) for x in self.apps]
                assert_equal(sorted(sel_app), sorted(exp_app))
            else:
                self.step.genInfo("Selected appliances: %s, Expected appliances: %s" % (sel_app, exp_app))
                assert_equal(sorted(sel_app), sorted(exp_app))
        
        self.step.genStep("Verify if selected appliances can be restored after clicking 'Cancel' button")
        self.tree.select(self.tree.el['link tree_root'])
        self.rct.be.button(ui_name=self.rct.el['button def_use_tree_sel']).click(1)#Select appliances from tree
        self.step.genInfo("Appliances selected: %s" % self.rct.getSelectedAppliances())
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click()
        exp_app = self.rct.getSelectedAppliances()
        self.tree.disselect(self.apps[0])
        self.rct.be.button(ui_name=self.rct.el['button def_use_tree_sel']).click(1)#Select appliances from tree
        self.step.genInfo("Click '%s' button" % self.rct.el['button def_cancel'])
        self.rct.be.button(ui_name=self.rct.el['button def_cancel']).click()
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        sel_app = self.rct.getSelectedAppliances()
        self.step.genInfo("Selected appliances: %s, Expected appliances: %s" % (sel_app, exp_app))
        assert_equal(sorted(sel_app), sorted(exp_app))
        
    def tearDown(self):
        try:
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
