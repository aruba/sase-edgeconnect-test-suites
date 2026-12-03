import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.common_tg,
    pytest.mark.test_template_groups_switch_unsave
]
class TestTemplateGroupsSwitchUnsave(unittest.TestCase):
    """
    Verify user is prompted when template group has unsaved changes and user switches to other tab or template group
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.tabnav=TabNav()
        
    def test_templateGroupsSwitchUnsave(self):
        tg = self.tg
        tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).set(tg.el['default_temp_group'])
        new_tg_name = genRandomChar("alphabet", 8)

        self.step.genStep("Switch to Route Policies template.")
        tg.switchTemplate(tg.el['link tn_route_policies'])

        self.step.genStep("Add one rule to make change")
        tg.be.button(ui_name=tg.el['button add_rule']).click(1)

        self.step.genStep("Switch to other tab from Default Template Group")
        other_opened_tabs = self.tabnav.openedTabs()
        other_opened_tabs.remove(tg.menu_nav[1])
        self.tabnav.switch(random.choice(other_opened_tabs))
        
        self.step.genStep("Verify dialog to save to default template group")
        assert_true(tg.be.text(ui_name=tg.el['text save_cfg_prompt_text'] % tg.el['default_temp_group'],
                               section=tg.el['section save_cfg']).is_displayed())
        tg.be.button(ui_name=tg.el['button discard'], section=tg.el['section save_cfg']).click(5)
        
        self.step.genStep("Add a new template group: %s." % new_tg_name)
        tg.addTempGroup(new_tg_name)
        self.step.genStep("Switch to Route Policies template.")
        tg.switchTemplate(tg.el['link tn_route_policies'])

        self.step.genStep("Add one rule to make change")
        tg.be.button(ui_name=tg.el['button add_rule']).click(2)

        self.step.genStep("Switch to other tab from new created template group")
        self.tabnav.switch(random.choice(other_opened_tabs))

        self.step.genStep("Verify dialog to save configuration pops up")
        assert_true(tg.be.text(ui_name=tg.el['text save_cfg_prompt_text'] % new_tg_name,
                               section=tg.el['section save_cfg']).is_displayed())
        
        self.step.genStep("Save changed configuration")
        tg.be.button(ui_name=tg.el['button save'], section=tg.el['section save_cfg']).click()
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
        self.step.genStep("Add one rule to make change")
        tg.be.button(ui_name=tg.el['button add_rule']).click(2)

        self.step.genStep("Switch to default template groups")
        tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).set(tg.el['default_temp_group'])

        self.step.genStep("Verify dialog to save configuration pops up")
        assert_true(tg.be.text(ui_name=tg.el['text save_cfg_prompt_text'] % new_tg_name, section=tg.el['section save_cfg']).is_displayed())
        
        self.step.genStep("Save changed configuration")
        tg.be.button(ui_name=tg.el['button save'], section=tg.el['section save_cfg']).click()
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
        self.step.genStep("Switch to Route Policies template.")
        tg.switchTemplate(tg.el['link tn_route_policies'])

        self.step.genStep("Add one rule to make change")
        tg.be.button(ui_name=tg.el['button add_rule']).click(1)

        self.step.genStep("Switch to other template group from Default Template Group")
        tg.be.select(section=tg.be.icon(attr=tg.el['icon temp_control_panel']).xpath).set(new_tg_name)

        self.step.genStep("Verify dialog to save configuration pops up")
        assert_true(tg.be.text(ui_name=tg.el['text save_cfg_prompt_text'] % tg.el['default_temp_group'],
                               section=tg.el['section save_cfg']).is_displayed())
        self.step.genStep("Discard changes")
        tg.be.button(ui_name=tg.el['button discard'], section=tg.el['section save_cfg']).click(5)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
