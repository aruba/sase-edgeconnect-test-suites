import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_recalc
]
class TestAppMgmtShaperRecalc(unittest.TestCase):
    """
    VXOA-43446: Verify option "Recalc on IF State Changes" can be changed and applied to appliacne.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_shaper_recalc(self):
        shaper = Shaper()
        self.step.genStep('Set option "{}" to true and apply.'.format(shaper.el['checkbox recalc_of_if']))
        shaper.be.checkbox(ui_name=shaper.el['checkbox recalc_of_if'], ignore_hidden=True).set(True)
        shaper.be.button(ui_name=shaper.el['button apply']).click(1)
        shaper.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Verify success message is dispalyed.')
        assert_true(shaper.be.text(ui_name=shaper.el['text apply_success']).is_displayed())
        
        self.step.genStep('Verify this value is set successfully by checking rest url.')
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], True)
        
        self.step.genStep('Set option "{}" to false and apply.'.format(shaper.el['checkbox recalc_of_if']))
        shaper.be.checkbox(ui_name=shaper.el['checkbox recalc_of_if'], ignore_hidden=True).set(False)
        shaper.be.button(ui_name=shaper.el['button apply']).click(1)
        shaper.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Verify success message is dispalyed.')
        assert_true(shaper.be.text(ui_name=shaper.el['text apply_success']).is_displayed())
        
        self.step.genStep('Verify this value is set successfully by checking rest url.')
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], False)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

