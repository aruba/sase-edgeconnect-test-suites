import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.erasenetworkmemory,
    pytest.mark.TestEraseSelectedAppliances
]
class TestEraseSelectedAppliances(unittest.TestCase):
    """
    Verify the selected appliance(s) can be erased network memory correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.msg = self.drive_data["messages"]
    
    def __verifyEntries(self, act, exp):
        act = [[_f for _f in x if _f] for x in act]
        self.step.genInfo("Actual entries: %s, expected entries: %s" % (act, exp))
        assert_true(assertRecordsEqual(act, exp))
    
    def __eraseNetworkMemory(self):
        self.step.genStep("Click on 'Erase Network Memory' button")
        self.erase.be.button(ui_name=self.erase.el['button erase']).click()
        assert_true(self.erase.isEraseMsgDisplayed(self.msg[0]))
        self.step.genInfo("%s" % self.msg[0])
        assert_true(self.erase.isEraseMsgDisplayed(self.msg[1]))
        self.step.genInfo("%s" % self.msg[1])
        self.step.genStep("Verify the erase network memory process is completed")
        
    def test_eraseSelectedAppliances(self):
        menu = Menu()
        tree = DynaTree()
        apps = tree.getAppIPName()
        self.erase = EraseNetworkMemory()
        exp_orig_entries = []
        exp_after_entries = []
        apps_list = []
        for app_ip,app_name in apps:
            apps_list.append([app_name])
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select a appliance(%s) in the tree." % app)
            tree.select(app)
            time.sleep(1)
            self.step.genStep("Open Erase Network Memory dialog")
            menu.open(self.erase.menu_nav[0], self.erase.menu_nav[1])
            self.step.genStep("Verify the entry related to '%s' is dispalyed" % app)
            act_orig_entries = self.erase.tb.data(columns=[self.erase.el['table hdr_duration'],self.erase.el['table hdr_details']],included = False)
            exp_orig_entries.append([app_name] + self.drive_data["orig_entry"])
            self.__verifyEntries(act_orig_entries, exp_orig_entries)
            
            self.__eraseNetworkMemory()
            
            exp_after_entries = [x+self.drive_data["after_entry"] for x in apps_list]
            act_after_entries = self.erase.tb.data(columns=self.erase.el['table hdr_duration'], included=False)
            self.__verifyEntries(act_after_entries, exp_after_entries)
            self.step.genStep("Close the Erase Network Memory dialog")
            self.erase.be.button(ui_name=self.erase.el['button close']).click()
        
        org_exp_entries = copy.deepcopy(exp_orig_entries)
        exp_after_entries_2 = []
        org_apps = copy.deepcopy(apps_list)
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect a appliance(%s) in the tree." % app)
            tree.disselect(app)
            apps_list.remove([app_name])
            
            self.step.genStep("Open Erase Network Memory dialog")
            menu.open(self.erase.menu_nav[0], self.erase.menu_nav[1])
            self.step.genStep("Verify the entry related to the remained appliance is dispalyed")
            act_orig_entries = self.erase.tb.data(columns=[self.erase.el['table hdr_duration'],self.erase.el['table hdr_details']],included = False)
            exp_orig_entries.remove([app_name] + self.drive_data["orig_entry"])
            if not apps_list:
                apps_list = org_apps
                exp_orig_entries = org_exp_entries
            self.__verifyEntries(act_orig_entries, exp_orig_entries)
        
            self.__eraseNetworkMemory()
        
            act_after_entries = self.erase.tb.data(columns=self.erase.el['table hdr_duration'], included=False)
            exp_after_entries_2 = [x+self.drive_data["after_entry"] for x in apps_list]
            self.__verifyEntries(act_after_entries, exp_after_entries_2)
            self.step.genStep("Close the Erase Network Memory dialog")
            self.erase.be.button(ui_name=self.erase.el['button close']).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
