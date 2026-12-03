import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsSearch
]
class TestTGACLsSearch(unittest.TestCase):
    """
    Verify the function of 'Search' works well.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGACLsSearch(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        tgels = tg.be.el['gms_templates']
        
        self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        self.step.genStep('Add 2 ACL rules with different source ip/subnet and dest ip/subnet.')
        ip_sub1 = "%s.%s.0.0/16" % (random.randint(1,126), random.randint(0,255))
        ip_sub2 = "%s.0.0.0/8" % random.randint(1,126)
        tg.be.button(ui_name=els['button add_rule']).click(1)
        tg.tb.set(value={els['table hdr_match_criteria']: 'Source IP/Subnet %s' % ip_sub1})
        tg.be.button(ui_name=els['button add_rule']).click(1)
        tg.tb.set(value={els['table hdr_match_criteria']: 'Dest IP/Subnet %s' % ip_sub2})
        time.sleep(2)
        cur_rules = tg.tb.data()
        
        for ip_sub in [ip_sub1, ip_sub2]:
            self.step.genStep('From search field, input the source/dest ip "%s" of the rule.' % ip_sub)
            tg.be.inputbox(ui_name=els['inputbox search']).set(ip_sub)
            exp_rule = [x for x in cur_rules if ip_sub in x[1]]
            cur_rule = tg.tb.data()
            self.step.genInfo('Current rule: %s, expected rule: %s' % (cur_rule, exp_rule))
            assert_true(assertRecordsEqual(cur_rule, exp_rule))
        
        self.step.genStep('Clear the search field.')
        tg.be.inputbox(ui_name=els['inputbox search']).set('\ue007')
        
        self.step.genStep('All rules are displayed.')
        exp_rules = list(cur_rules)
        cur_rules = tg.tb.data()
        self.step.genInfo('Current rules: %s, expected rules: %s' % (cur_rules, exp_rules))
        assert_true(assertRecordsEqual(cur_rules, exp_rules))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
