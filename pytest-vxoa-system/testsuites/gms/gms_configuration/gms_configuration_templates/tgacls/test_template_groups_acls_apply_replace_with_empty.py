import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsApplyReplaceWithEmpty
]
class TestTGACLsApplyReplaceWithEmpty(unittest.TestCase):
    """
    Verify applying template with empty ACL to appliance using Replace
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
        self.gms_window = Sel().getCurrentWindow()
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGACLsApplyReplaceWithEmpty(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        self.tgels = tgels = tg.be.el['gms_templates']
        tg.tb(index=els['table hdr_prio'])
        temp = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group '%s'" % temp)
        tg.addTempGroup(temp)
        
        self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        self.step.genStep("Get currently selected acl")
        cur_acl = tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).value
        
        self.step.genStep("Enable Radio 'Replace'")
        tg.be.radiobutton(ui_name=els['radiobutton replace'], axes='preceding',ignore_hidden=True).set()
        assert_true(tg.be.radiobutton(ui_name=els['radiobutton replace'],axes='preceding',ignore_hidden=True).value)
        
        self.step.genStep("Delete all ACL rules")
        tg.tb.delete()
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the ACL is empty")
        assert_equal(tg.tb.data(), [])
    
        self.step.genStep('On appliance, navigate to Configuration Access-lists page.')
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp().login())
        self.acl = acl = AclAp()
        self.aclel = aclel = acl.be.el["vxoa_conf_acl"]
        
        self.step.genStep('Select ACL "%s"' % cur_acl)
        if cur_acl in acl.be.select(comment='ACL Name').options:
            acl.be.select(comment='ACL Name').set(cur_acl)
        else:
            acl.be.button(ui_name=aclel['button def_add_acl']).click(1)
            acl.be.inputbox(ui_name=aclel['inputbox acl_name'], ignore_hidden=True).set(cur_acl)
            acl.be.button(ui_name=aclel['button add']).click(1)
            
        self.step.genStep('Add a new rule')
        acl.tb.delete()
        acl.be.button(ui_name=aclel['button def_add_entry']).click()
        acl.be.button(ui_name=aclel['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the new rule is created')
        assert_equal(len(acl.tb.data()), 1)
        assert_equal(len(acl.parseACLRest()[cur_acl]), 1)
        
        self.step.genStep('On GMS, select the appliance we added ACLs on it from the tree')
        Sel().switchWindow(self.gms_window)
        app = ApMgmGlobals().getAppliance()
        app = app['mgmt_addr'] + " (" + app['name'].upper() + ")"
        DynaTreeGms().select(app)
        
        self.step.genStep("Enable the ACLs template checkbox, click 'Apply Templates' and apply the the template")
        tg.applyTemp([tgels["link tn_acls"]])
        
        self.step.genStep('On appliance, check the Access-lists page')
        Sel().switchWindow(self.app_window)
        Sel().refresh()
        
        self.step.genStep('Verify the ACL is deleted')
        assert_true(cur_acl not in acl.be.select(comment='ACL Name').options)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.app_window)
            self.acl.delAllACLs()
            LogoutAp().logout()
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
