import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaDefaultView,
    pytest.mark.sanity_test
]
class TestSqaDefaultView(unittest.TestCase):
    """
    sel-676:Verify the default view of Schedule QosMap Activation dialog.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
    
    def test_SqaDefaultView(self):
        self.step.genStep('Open dialog "%s".' % self.page.el['text title'])
        Menu().open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify title is "%s".' % self.page.el['text title'])
        assert_equal(self.page.be.icon(attr=self.page.el['icon qosmap_title'], ignore_hidden=True, attr_partial=False).text, self.page.el['text title'])
        
        self.step.genStep('Click on "%s" button to close the dialog.' % self.page.el['button def_cancel'])
        self.qosmap_dlg = self.page.be.icon(attr=self.page.el['icon qosmap_dlg'], ignore_hidden=True).xpath
        self.page.be.button(ui_name=self.page.el['button def_cancel'], section=self.qosmap_dlg).click(3)
        
        self.step.genStep('Select appliances and re-open the dialog.')
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        time.sleep(5)
        Menu().open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify title is "%s".' % self.page.el['text title'])
        assert_equal(self.page.be.icon(attr=self.page.el['icon qosmap_title'], ignore_hidden=True, attr_partial=False).text, self.page.el['text title'])
        
        self.step.genStep('Verify the default elements are displayed.')
        self.exp_btn_status = {self.page.el['button def_add']:False,
                               self.page.el['button def_schedule_qosmap']:False,
                               self.page.el['button def_cancel']:True}
        for key,val in self.page.be.dict_filter(self.page.el,[' def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.qosmap_dlg)
            assert_true(tgt_el.is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])
        
        self.step.genStep('Verify table headers are correct.')
        exp_hdr = list(self.page.be.dict_filter(self.page.el, ['tb1_']).values())
        act_hdr = self.page.tb1.header
        self.step.genInfo('Exp: %s, act: %s.' % (exp_hdr, act_hdr))
        assert_equal(sorted(exp_hdr), sorted(act_hdr))
        
        exp_hdr = list(self.page.be.dict_filter(self.page.el, ['tb2_']).values())
        act_hdr = [x for x in self.page.tb2.header if x]
        self.step.genInfo('Exp: %s, act: %s.' % (exp_hdr, act_hdr))
        assert_equal(sorted(exp_hdr), sorted(act_hdr))
        
        self.step.genStep('Verify 2 entries are in the 2nd table by default and can not be deleted.')
        assert_equal(len(self.page.tb2.data()), 2)
        self.page.tb2.delete()
        assert_equal(len(self.page.tb2.data()), 2)
        
        self.step.genStep('Click on "%s" button to close the dialog.' % self.page.el['button def_cancel'])
        self.page.be.button(ui_name=self.page.el['button def_cancel'], section=self.qosmap_dlg).click(3)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
