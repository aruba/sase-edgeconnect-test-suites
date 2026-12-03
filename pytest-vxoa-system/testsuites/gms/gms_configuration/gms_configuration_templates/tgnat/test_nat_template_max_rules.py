import pytest
from api.common.gms_dependency import *
from api.common.appliancerestsession import RestURL, applianceGet

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatMaxRules
]
class TestTgNatMaxRules(unittest.TestCase):
    """
    Verify max rules can be applied to appliances and more than max rules can not be applied to appliances.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_nat"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        self.tg.tb(index=self.els['table hdr_pri'])
        self.spa = ApMgmGlobals.getAppliance()
        
    def getCurRuelsNum(self, other_app='no'):
        opt = applianceGet(RestURL.NAT_MAPS, other_app)
        num = 0
        for m in list(opt['data'].keys()):
            num += opt['data'][m]['prio'].__len__()
            num -= 1
        return num
        
    def test_TgNatMaxRules(self):
        self.step.genStep('Open page templates and create a test group.')
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        
        self.step.genStep('Select template NAT and click advanced-button.')
        self.tg.switchTemplate(self.els["link tn_nat"])
        ctn_sec = self.tg.be.icon(attr=self.els['icon ctn_sec']).xpath
        adv_sec = self.tg.be.icon(attr=self.els['icon ad_content'], section=ctn_sec)
        
        self.step.genStep('Select test appliance from tree menu.')
        DynaTree().select(self.spa["mgmt_addr"] + " (" + self.spa["name"].upper() + ")")
        
        self.step.genStep('Get max nat rule number "A" of test appliance can accept.')
        max_a = applianceGet(RestURL.SCALARS)['maxNatMapEntries']
        
        self.step.genStep('Add A+1 rules to nat policies template.')
        i = 0
        num = max_a
        btn_adv = self.tg.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec)
        btn_adv.click()
        btn_add_rule = self.tg.be.button(ui_name=self.els['button add_rule'], section=adv_sec)
        while i < num:
            btn_add_rule.click(0.5)
            i += 1
        self.tg.be.radiobutton(ui_name=self.els['radiobutton replace'], axes='preceding-sibling').set(True)
            
        self.step.genStep('Save and apply, verify the apply failed.')
        result = self.tg.applyTemp(self.els["link tn_nat"])
        assert_true('can only support' in list(result.values())[0].values()[0])
        
        self.step.genStep('Delete one rule from nat table.')
        self.tg.tb.delete(row=1)
        
        self.step.genStep('Save and apply, verify the apply pass.')
        result = self.tg.applyTemp(self.els["link tn_nat"])
        assert_true('Modified 1 existing map' in list(result.values())[0].values()[0])
        
        self.step.genStep('Verify rules in template is added into appliance through checking rest URL.')
        cur_b_new = self.getCurRuelsNum()
        assert_equal(max_a, cur_b_new)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the test template group and apply default nat template to all appliances.')
            self.tg.switchTempGroup(self.els["default_temp_group"])
            self.tg.applyTemp(self.els['link tn_nat'])
            self.tg.delTempGroup(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
