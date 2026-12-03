import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsApplyMerge,
    pytest.mark.sanity_test
]
class TestTGACLsApplyMerge(unittest.TestCase):
    """
    Verify applying ACLs template to appliances with Merge
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
        self.gms_window = Sel().getCurrentWindow()
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGACLsApplyMerge(self):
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
        
        self.step.genStep("Enable Radio 'Merge'")
        tg.be.radiobutton(ui_name=els['radiobutton merge'], section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).set()
        assert_true(tg.be.radiobutton(ui_name=els['radiobutton merge'], section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).value)
        
        self.step.genStep('Add 2 new rules: A and B and delete other rules')
        tg.tb.delete()
        exp_tb = tg.tb.data([els['table hdr_prio']])
        priorities = list(map(str, random.sample(list(range(1,65535)), 3)))
        for pri in priorities[0:2]:
            tg.be.button(ui_name=els['button add_rule']).click()
            tg.tb.set(value={els['table hdr_prio']:pri})
            exp_tb.append([pri])
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('ACLs added correctly. A and B are in the list')
        cur_tb = tg.tb.data([els['table hdr_prio']])
        self.step.genInfo('Expected data: %s, actual data: %s' % (exp_tb, cur_tb))
        assert_true(assertRecordsEqual(exp_tb, cur_tb))
        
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
        
        self.step.genStep('Add 2 new rules: B and C and delete the other rules')
        acl.tb.delete()
        exp_tb = tg.tb.data([els['table hdr_prio']])
        for pri in priorities[1:]:
            acl.be.button(ui_name=aclel['button def_add_entry']).click()
            acl.tb.set(value={els['table hdr_prio']:pri})
            exp_tb.append([pri])
        acl.be.button(ui_name=aclel['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep('The ACLs added correctly, B and C are in the list')
        cur_tb = tg.tb.data([els['table hdr_prio']])
        self.step.genInfo('Expected data: %s, actual data: %s' % (exp_tb, cur_tb))
        assert_true(assertRecordsEqual(exp_tb, cur_tb))
        app_rules = acl.tb.data([''], False)
        
        self.step.genStep('On gms, make some changes on rule B so that B is different with the B on appliance.')
        Sel().switchWindow(self.gms_window)
        comment = genRandomChar("alphabet", 8)
        tg.tb.select(row=priorities[1], column=els['table hdr_prio'])
        tg.tb.set(value={els['table hdr_comment']:comment})
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('The ACL B can be modified correctly')
        cur_tb = tg.tb.data([els['table hdr_prio'], els['table hdr_comment']])
        self.step.genInfo('Expected data: %s, actual data: %s' % ([priorities[1], comment], cur_tb))
        assert_true([priorities[1], comment] in cur_tb)
        gms_rules = tg.tb.data([''], False)
        
        self.step.genStep('Select the appliance we added ACLs on it from the tree.')
        app = ApMgmGlobals().getAppliance()
        app = app['mgmt_addr'] + " (" + app['name'].upper() + ")"
        DynaTreeGms().select(app)
        
        self.step.genStep("Enable the ACLs template checkbox, click 'Apply Templates' and apply the the template")
        tg.applyTemp([tgels["link tn_acls"]])
        
        self.step.genStep('On appliance, check the Access-lists page')
        Sel().switchWindow(self.app_window)
        Sel().refresh()
        acl.be.select(comment='ACL Name').set(cur_acl)
        
        self.step.genStep('The rules are merged together. There should have A,B,C. And B from template should overwrite B on appliance.')
        exp_rules = gms_rules + [x for x in app_rules if priorities[1] not in x]
        act_rules = acl.tb.data([''], False)
        self.step.genInfo("Exp rules: %s, act rules: %s" % (exp_rules, act_rules))
        assert_true(assertRecordsEqual(exp_rules, act_rules))
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.app_window)
            self.acl.tb.delete()
            self.acl.be.button(ui_name=self.aclel['button def_apply']).click()
            self.acl.waitWaitingDialogInvisiable()
            LogoutAp().logout()
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
