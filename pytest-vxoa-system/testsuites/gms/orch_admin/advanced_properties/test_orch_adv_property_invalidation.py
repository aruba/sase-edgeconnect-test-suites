import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.advanced_properties,
    pytest.mark.test_advPropertiesInvalidation
]

class TestAdvPropertiesInvalidation(unittest.TestCase):
    """
    Sel-1352:Invalidation test for every property.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_advPropertiesInvalidation(self):
        self.aps = aps = AdvProperties()
        menu = Menu()
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        
        all_pro = aps.be.dict_filter(aps.el, ['text pro_'])
        bool_pro = [all_pro.pop('text pro_daod'), all_pro.pop('text pro_et')]
        for not_number in ['text pro_etn','text pro_mi','text pro_sec','text pro_sep','text pro_sic','text pro_sip']:
            all_pro.pop(not_number)
        for ppty in all_pro:
            self.aps.be.inputbox(comment='Search',section=self.aps.el['text title']).set(all_pro[ppty])
            err_msg = all_pro[ppty] + ' ' + aps.el['text err_msg']
            self.step.genStep('Clear value for "{}", and verify error message "{}" is popped out.'.format(all_pro[ppty], err_msg))
            self.aps.tb.set(1, [None,'\ue007'])
            assert_true(aps.be.text(ui_name=err_msg).is_displayed())
            self.step.genStep('Input a number to close the message.')
            self.aps.tb.set(1, [None,1])
            self.step.genStep('Input a none-number character for "{}" and verify error message "{}" is popped out.'.format(all_pro[ppty],err_msg))
            self.aps.tb.set(1, [None,genRandomChar('alphabet', 2)])
            assert_true(aps.be.text(ui_name=err_msg).is_displayed())
            self.step.genStep('Input a number to close the message.')
            self.aps.tb.set(1, [None,1])
            
        for ppty in bool_pro:
            self.aps.be.inputbox(comment='Search',section=self.aps.el['text title']).set(ppty)
            err_msg = ppty + ' ' + aps.el['text err_msg1']
            self.step.genStep('Clear value for "{}", and verify error message "{}" is popped out.'.format(ppty, err_msg))
            self.aps.tb.set(1, [None,'\ue007'])
            assert_true(aps.be.text(ui_name=err_msg).is_displayed())
            self.step.genStep('Input true to close the message.')
            self.aps.tb.set(1, [None,'true'])
            self.step.genStep('Input a string that not true or false for "{}" and verify error message "{}" is popped out.'.format(ppty,err_msg))
            self.aps.tb.set(1, [None,genRandomChar(length=2)])
            assert_true(aps.be.text(ui_name=err_msg).is_displayed())
            self.step.genStep('Input a number to close the message.')
            self.aps.tb.set(1, [None,'false'])
    
    def tearDown(self):
        try:
            self.step.genStep('Close this dialog and logout.')
            self.aps.be.button(ui_name=self.aps.el['button xclose'], section=self.aps.el['text title']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
