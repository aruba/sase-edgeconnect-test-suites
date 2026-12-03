import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyDefaultView
]
class TestOptPolicyDefaultView(unittest.TestCase):
    """
    Verify the default view of "Optimization Policy" page is right.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
            
    def test_optPolicyDefaultView(self):
        opt = Optimization()
        optel = dict(list(opt.ens.items())+list(opt.el.items()))
        self.step.genStep('Verify the elements are displayed in the page correctly')
        items1 = list(opt.be.dict_filter(optel, ['text title', 'button add_map', 'button del_map', 
        'button rename_map', 'button add_rule', 'checkbox', 'select ', 'inputbox search',
        'link access_lists', 'link route_policy', 'link qos_policy']).items())
        sec_all = opt.be.icon(attr=optel['icon whole_page']).xpath
        for key,val in items1:
            assert_true(opt.be.auto_detect(element_type=key, ui_name=None if 'checkbox' in key or 'select' in key else val, section=sec_all).is_displayed())
        
        self.step.genStep('Verify buttons Apply and Cancel status')
        assert_false(opt.be.button(ui_name=optel['button apply']).is_enabled())
        assert_false(opt.be.icon(attr=optel['icon cancel']).is_enabled())
        
        self.step.genStep('Verify help content is displayed when clicking "?"')
        opt.be.text(ui_name=opt.be.el['common_element']['text help']).click()
        assert_true(opt.be.icon(attr=opt.be.el['common_element']['icon help_content']).is_displayed())
        opt.be.text(ui_name=opt.be.el['common_element']['text help']).click(3)
        assert_false(opt.be.icon(attr=opt.be.el['common_element']['icon help_content']).is_displayed())
        
        self.step.genStep('Verify active map is displayed correctly')
        rest_data = opt.getMapsDataByRest()
        active_map = opt.getActiveMapNameByRest()
        assert_equal(active_map, opt.be.icon(attr=optel['icon active_map']).text)
        
        self.step.genStep('Verify total and max rules is displayed correctly')
        total = 0
        for m in list(rest_data.keys()): total += len(rest_data[m])-1
        assert_equal(str(total), opt.be.icon(attr=optel['icon total']).text)
        assert_equal(optel['text sum_max_entries'], opt.be.icon(attr=optel['icon max']).text)
        
        self.step.genStep('Verify table header is displayed correctly')
        exp_hdr = sorted(opt.be.dict_filter(optel, ['table hdr']).values())
        act_hdr = sorted([_f for _f in opt.tb.header if _f])
        assert_equal(exp_hdr, act_hdr)
        
        self.step.genStep('Verify default rule is displayed, and the default values are right.')
        def_values = opt.convert2BoolForRule(self.drive_data['def_rule'])
        self.step.genInfo('Exp: %s' % def_values)
        assert_true(def_values in opt.tb.data([''], False))
        self.step.genStep('Verify some fields of default rule can not be edited.')
        hdrs = opt.tb.header[0:1]
        self.step.genInfo('Headers are %s.' % hdrs)
        for hdr in hdrs:
            assert_false(opt.tb.select(row=self.drive_data['def_rule'][0], column=hdr)['editable'])
            
        self.step.genStep('Verify the default rule can not be deleted.')
        opt.tb.delete()
        assert_equal([def_values], opt.tb.data([''], False))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
