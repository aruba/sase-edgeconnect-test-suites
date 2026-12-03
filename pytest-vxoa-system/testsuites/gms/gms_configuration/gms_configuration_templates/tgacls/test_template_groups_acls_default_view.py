import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsDefaultView,
    pytest.mark.sanity_test
]
class TestTGACLsDefaultView(unittest.TestCase):
    """
    Verify the Acls template in Default Template Group.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGACLsDefaultView(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_netflow"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        self.step.genStep('Verify all default elements are displayed')
        for key,val in list(tg.be.dict_filter(els, ['text title', 'add_acl', 'del_acl', 'rename_acl', 
                                             'add_rule', 'radiobutton', 'inputbox search', 'select acl']).items()):
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).is_displayed())
        assert_equal(sorted([_f for _f in tg.tb.header if _f]), sorted(tg.be.dict_filter(els, ['hdr_']).values()))
            
        self.step.genStep('Verify buttons status')
        for btn,stat in list({'button add_acl':True, 'button del_acl':False, 'button rename_acl':True, 'button add_rule':True}.items()):
            self.step.genInfo("Button '%s' is enabled: %s" % (els[btn], str(stat).lower()))
            eval("assert_%s(tg.be.button(ui_name=els[btn]).is_enabled())" % str(stat).lower())
        
        self.step.genStep('Verify only "%s" in the list' % els['text newacl'])
        assert_equal([els['text newacl']], tg.be.select(ui_name=els['select acl'], section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
        
        self.step.genStep('Verify radiobutton "%s" is selected' % els['radiobutton merge'])
        assert_true(tg.be.radiobutton(ui_name=els['radiobutton merge'], section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).value)
        assert_false(tg.be.radiobutton(ui_name=els['radiobutton replace'], section=tg.be.icon(attr=tgels['icon temp_cont']).xpath,axes='preceding').value)
        
        self.step.genStep('Verify no entry is displayed in the table')
        assert_equal([], tg.tb.data())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
