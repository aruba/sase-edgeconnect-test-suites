import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.bypass,
    pytest.mark.TestBypassSelectedAppliances
]
class TestBypassSelectedAppliances(unittest.TestCase):
    """
    Verify the selected appliance(s) can be enabled/disabled bypass correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.msg = self.drive_data["messages"]
        
    def __verifyEntries(self, act, exp):
        self.step.genInfo("Actual entries: %s, expected entries: %s" % (act, exp))
        assert_true(assertRecordsEqual(act, exp))
        
    def __enableBypass(self, enable, msgs):
        if enable:
            self.step.genStep("Enable bypass for the appliance(s)")
            self.step.genStep("Select 'Enable' radio button")
            self.bypass.enableBypass()
        else:
            self.step.genStep("Disable bypass for the appliance(s)")
            self.step.genStep("Select 'Disable' radio button")
            self.bypass.disableBypass()
        self.bypass.be.button(ui_name=self.bypass.el['button bypass']).click()
        assert_true(self.bypass.isBypassMsgDisplayed(msgs[0]))
        self.step.genInfo("%s" % msgs[0])
        assert_true(self.bypass.isBypassMsgDisplayed(msgs[1]))
        self.step.genInfo("%s" % msgs[1])
        self.step.genStep("Verify the bypass process is completed")
        time.sleep(5)
        
    def test_bypassSelectedAppliances(self):
        menu = Menu()
        tree = DynaTree()
        apps = tree.getAppIPName()
        self.bypass = Bypass()
        exp_orig_entries = []
        exp_after_entries = []
        apps_list = []
        for app_ip,app_name in apps:
            apps_list.append([app_name])
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select a appliance(%s) in the tree." % app)
            tree.select(app)
            self.step.genStep("Open Bypass dialog")
            menu.open(self.bypass.menu_nav[0], self.bypass.menu_nav[1])
            self.step.genStep("Verify the entry related to '%s' is dispalyed" % app)
            act_orig_entries = self.bypass.tb.data(columns=self.bypass.el['table hdr_details'], included=False)
            exp_orig_entries.append([app_name] + self.drive_data["orig_entry"])
            self.__verifyEntries(act_orig_entries, exp_orig_entries)
            
            self.__enableBypass(True, self.msg[0:2])
            act_after_entries = self.bypass.tb.data()
            exp_after_entries = [x+self.drive_data["after_entry_enable"] for x in apps_list]
            self.__verifyEntries(act_after_entries, exp_after_entries)
            
            self.__enableBypass(False, self.msg[2:4])
            act_after_entries = self.bypass.tb.data()
            exp_after_entries = [x+self.drive_data["after_entry_disable"] for x in apps_list]
            self.__verifyEntries(act_after_entries, exp_after_entries)
            
            self.step.genStep("Close the Bypass dialog")
            self.bypass.be.button(ui_name=self.bypass.el['button close']).click()
        
        org_exp_entries = copy.deepcopy(exp_orig_entries)
        org_apps = copy.deepcopy(apps_list)
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect a appliance(%s) in the tree." % app)
            tree.disselect(app)
            apps_list.remove([app_name])
            
            self.step.genStep("Open Bypass dialog")
            menu.open(self.bypass.menu_nav[0], self.bypass.menu_nav[1])
            self.step.genStep("Verify the entry related to the remained appliance is dispalyed")
            act_orig_entries = self.bypass.tb.data(columns=self.bypass.el['table hdr_details'], included=False)
            exp_orig_entries.remove([app_name] + self.drive_data["orig_entry"])
            if not apps_list:
                apps_list = org_apps
                exp_orig_entries = org_exp_entries
            self.__verifyEntries(act_orig_entries, exp_orig_entries)
        
            self.__enableBypass(True, self.msg[0:2])
            act_after_entries = self.bypass.tb.data(columns=[self.bypass.el['table hdr_appliance'],self.bypass.el['table hdr_bypass'],self.bypass.el['table hdr_details']])
            exp_after_entries = [x+self.drive_data["after_entry_enable"] for x in apps_list]
            self.__verifyEntries(act_after_entries, exp_after_entries)
        
            self.__enableBypass(False, self.msg[2:4])
            act_after_entries = self.bypass.tb.data(columns=[self.bypass.el['table hdr_appliance'],self.bypass.el['table hdr_bypass'],self.bypass.el['table hdr_details']])
            exp_after_entries = [x+self.drive_data["after_entry_disable"] for x in apps_list]
            self.__verifyEntries(act_after_entries, exp_after_entries)
            self.step.genStep("Close the Bypass dialog")
            self.bypass.be.button(ui_name=self.bypass.el['button close']).click()
            

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
