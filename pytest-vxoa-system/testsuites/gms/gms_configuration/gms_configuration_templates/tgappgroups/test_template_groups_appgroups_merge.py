import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_merge
]
class TestTemplateGroupsAppgroupsMerge(unittest.TestCase):
    """
    Verify if Merge selected, original entries will be kept and if 
    both have a group with the same name, the content will be combined on the appliance. 
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.new_tg_name = genRandomChar("alphabet", 8)
        self.els = self.tg.be.el['gms_templates']
        self.ag_els = self.tg.be.el['gms_templates_appgroups']
        self.success_status = self.drive_data["success_prompt"][0]
        self.step.genStep("Get original application groups on appliances")
        self.orig_appgroup_a = self.tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS))
        self.step.genInfo("Original app groups: %s" % self.orig_appgroup_a)
        self.spa = ApMgmGlobals.getAppliance()
        self.test_app = self.spa['mgmt_addr'] + ' ' + '(' + self.spa['name'].upper() + ')'
        
    def test_templateGroupsAppgroupsMerge(self):
        tg = self.tg
        new_tg_name = self.new_tg_name
        els = self.els
        ag_els = self.ag_els
        test_app = self.test_app

        self.step.genStep("Create a new template group %s" % new_tg_name)
        tg.addTempGroup(new_tg_name)

        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(5)
        tg.be.radiobutton(ui_name = ag_els['radiobutton merge']).set(True)

        self.step.genStep("Delete default groups.")
        tg.tb.delete(row=1)

        self.step.genStep("Select one original entry and modify the applications")
        orig_group_a = random.choice(self.orig_appgroup_a)
        self.step.genInfo("orignal group %s is selected" % orig_group_a)
        tg.be.button(ui_name = ag_els['button add_group']).click(1)
        tg.tb.set( value={ag_els['table hdr_grpname']:orig_group_a})

        tg.tb.select(column = ag_els['table hdr_apps'])
        tg.be.button(ui_name = ag_els['button select_opts']).click()
        tg.be.text(ui_name = ag_els['text unselect_all_app']).click()
        all_apps = tg.getAllAppsList()
        moreapp = random.choice([x for x in all_apps if not x in orig_group_a[1]])
        self.step.genInfo("one more app: %s" % moreapp)
        tg.be.checkbox(ui_name = moreapp, section = ag_els['section builtin_apps']).set(True)
        
        self.step.genStep("Add new application groups")
        tg.be.button(ui_name = ag_els['button add_group']).click(2)
        group_name = genRandomChar("alphabet", 8)
        tg.tb.set(value = {ag_els['table hdr_grpname']:group_name})
        tg.tb.select(column = ag_els['table hdr_apps'])
        tg.be.button(ui_name = ag_els['button select_opts']).click()
        app = random.choice(tg.getAllAppsList())
        tg.be.checkbox(ui_name = app, section = ag_els['section builtin_apps']).set(True)
        tg.be.button(ui_name = els['button save']).click(5)

        curr_groups = selColumns(tg.tb.data(),[0,1])

        self.step.genStep("Apply the template")
        self.step.genInfo("Select one appliance of testbed.")
        DynaTree().select(test_app)

        self.step.genInfo("enable Application Groups template")
        status = tg.applyTemp([els["link tn_app_groups"]])
        assert_equal(self.success_status, status[self.spa['name'].upper()][els['link tn_app_groups']])

        self.step.genStep("Verify Application groups on appliance")
        
        curr_appgroups_spa = tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS))
        
        self.step.genInfo("Current application groups on appliance: %s" % curr_appgroups_spa)
        merged_app_list = list(orig_group_a[1])
        merged_app_list.append(moreapp)
        assert_true(orig_group_a  not in curr_appgroups_spa)
        self.step.genInfo("Merged entry: %s" % [orig_group_a[0], sorted(merged_app_list)])
        assert_true([orig_group_a[0], sorted(merged_app_list)] in curr_appgroups_spa)
        self.step.genInfo("new added group: %s" % [curr_groups[1][0], sorted(curr_groups[1][1].split(','))])
        assert_true([curr_groups[1][0], sorted(curr_groups[1][1].split(','))] in curr_appgroups_spa) 
        assert_equal(len([x for x in curr_appgroups_spa if x in self.orig_appgroup_a]), len(self.orig_appgroup_a) -1)
        assert_equal(len(curr_appgroups_spa) ,len(self.orig_appgroup_a) + 1)

    def tearDown(self):
        try:
            self.step.genStep("Restore the appliaction groups on appliance")
            self.tg.be.radiobutton(ui_name = self.ag_els['radiobutton replace'], axes='preceding-sibling').set(True)
            self.tg.tb.delete()
            self.tg.applyAppGroups(self.orig_appgroup_a)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
