import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsystem,
    pytest.mark.test_template_groups_system_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSystemApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--System.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tree = DynaTree()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TemplateGroupsSystemApplySetting(self):
        self.els = self.tg.be.el['gms_templates_system']
        self.tgels = self.tg.be.el['gms_templates']
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_system"])
        self.tg.switchTemplate(self.tgels["link tn_system"])
        
        self.step.genStep("Change Settings")
        ui_data = {}
        for key,val in list(self.tg.be.dict_filter(self.els, ['checkbox', 'inputbox', 'select']).items()):
            if key in ['checkbox']:
                self.tg.be.checkbox(ui_name=self.els["checkbox '%s'"] % val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').set(random.choice([True,False]))
            elif key in ['inputbox']:
                self.tg.be.inputbox(ui_name=self.els["inputbox '%s'"] % val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').set(str(random.randint(1,100)))
            elif key in ['select']:
                list_sel = self.tg.be.select(ui_name=self.els["select '%s'"] % val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').options
                self.tg.be.select(ui_name=self.els["select '%s'"] % val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').set(random.choice(list_sel))
            
        for key,val in list(self.tg.be.dict_filter(self.els, ['checkbox', 'inputbox', 'select']).items()):
            ui_data[val] = self.tg.be.auto_detect(element_type=key, ui_name=val, section=self.els['text title'], ignore_hidden=True, axes='following-sibling').value
        self.step.genInfo("ui_data === %s." % (ui_data))
        
        self.step.genStep("Select two appliance")
        self.tree.select(self.tree.el['link tree_root'])
        sp1 = ApMgmGlobals.getAppliance()
        self.sp1_name = sp1['name'].upper()
        sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp2_name = sp2['name'].upper()
        
        self.step.genStep("Apply the template %s" % self.tgels["link tn_system"])
        success_msg = self.tg.applyTemp(self.tgels["link tn_system"])
        success_msg_1 = success_msg[self.sp1_name][self.tgels["link tn_system"]]
        success_msg_2 = success_msg[self.sp2_name][self.tgels["link tn_system"]]
        assert_equal(self.els["text success_status"], success_msg_1)
        assert_equal(self.els["text success_status"], success_msg_2)
        
        self.step.genStep("Get the appliance data that user defined by REST URL")
        actual_data1 = self.tg.parseSystemRest('yes')
        assert_equal(sorted(ui_data),sorted(actual_data1))
        
        self.step.genStep("Get the other appliance data that user defined by REST URL")
        actual_data2 = self.tg.parseSystemRest('no')
        assert_equal(sorted(ui_data),sorted(actual_data2))
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            self.tg.delTempGroup()
            self.tg.applyTemp(self.tgels["link tn_system"])      
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
