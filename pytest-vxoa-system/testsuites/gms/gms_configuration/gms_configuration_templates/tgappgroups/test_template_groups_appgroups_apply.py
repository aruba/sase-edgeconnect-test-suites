import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_apply
]
class TestTemplateGroupsAppgroupsApply(unittest.TestCase):
    """
    Verify user can add/update/delete groups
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
        self.orig_appgroup_b = self.tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS, other_app='yes'))
        self.step.genInfo("Original app groups: %s %s" % (self.orig_appgroup_a, self.orig_appgroup_b))
        self.spa = ApMgmGlobals.getAppliance()
        self.test_app = self.spa['mgmt_addr'] + ' ' + '(' + self.spa['name'].upper() + ')'
        self.spb =  ApMgmGlobals.getOtherAppliance()
        self.test_other_app =  self.spb['mgmt_addr'] + ' ' + '(' + self.spb['name'].upper() + ')'
        
    def test_templateGroupsAppgroupsApply(self):
        tg = self.tg
        new_tg_name = self.new_tg_name
        els = self.els
        ag_els = self.ag_els
        test_app = self.test_app
        test_other_app = self.test_other_app

        self.step.genStep("Create a new template group %s" % new_tg_name)
        tg.addTempGroup(new_tg_name)

        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(5)
        tg.be.radiobutton(ui_name = ag_els['radiobutton replace'], axes='preceding-sibling').set(True)

        self.step.genStep("Delete default groups.")
        tg.tb.delete()

        self.step.genStep("Add application groups")
        for i in range(int(self.drive_data['num_groups'][0])):
            tg.be.button(ui_name = ag_els['button add_group']).click(2)
            group_name = genRandomChar("alphabet", 8)
            tg.tb.set(value = {ag_els['table hdr_grpname']:group_name})
            tg.tb.select(column = ag_els['table hdr_apps'])
            tg.be.button(ui_name = ag_els['button select_opts']).click()
            app = random.choice(tg.getAllAppsList())
            tg.be.checkbox(ui_name = app, section = ag_els['section builtin_apps']).set(True)
        tg.be.button(ui_name = els['button save']).click(5)

        curr_groups = tg.tb.data([''],False)

        self.step.genInfo("Select one appliance of testbed.")
        DynaTree().select(test_app)

        self.step.genStep("Apply the template")
        status = tg.applyTemp([els["link tn_app_groups"]])
        assert_equal(self.success_status, status[self.spa['name'].upper()][els['link tn_app_groups']])


        self.step.genStep("Verify Application groups on appliance")
        
        curr_appgroups_spa = tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS))
        assert_equal(sorted([[x[0], sorted(x[1].split(','))] for x in curr_groups]), sorted(curr_appgroups_spa))

        self.step.genStep("Select one more appliance and apply the template")
        DynaTree().select(test_other_app)
        status = tg.applyTemp([els["link tn_app_groups"]])
        assert_equal(self.success_status, status[self.spa['name'].upper()][els['link tn_app_groups']])
        assert_equal(self.success_status, status[self.spb['name'].upper()][els['link tn_app_groups']])

        self.step.genStep("Verify Application groups on appliances")
        curr_appgroups_spa = tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS))
        assert_equal(sorted([[x[0], sorted(x[1].split(','))] for x in curr_groups]), sorted(curr_appgroups_spa))
        curr_appgroups_spb = tg.parseAppGroupsRest(applianceGet(RestURL.USER_APP_GROUPS, other_app='yes'))
        assert_equal(sorted([[x[0], sorted(x[1].split(','))] for x in curr_groups]), sorted(curr_appgroups_spb))

    def tearDown(self):
        try:
            self.step.genStep("Restore the appliaction groups on appliance")
            self.tg.be.radiobutton(ui_name = self.ag_els['radiobutton replace'], axes='preceding-sibling').set(True)
            self.tg.tb.delete()
            DynaTree().disselect(self.test_other_app)
            self.tg.applyAppGroups(self.orig_appgroup_a)

            DynaTree().disselect(self.test_app)
            DynaTree().select(self.test_other_app)
            self.tg.tb.delete()
            self.tg.applyAppGroups(self.orig_appgroup_b)

            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
