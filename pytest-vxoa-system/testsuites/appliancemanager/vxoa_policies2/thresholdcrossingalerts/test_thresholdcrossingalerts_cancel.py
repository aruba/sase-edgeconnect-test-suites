import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.thresholdcrossingalerts,
    pytest.mark.test_thresholdcrossingalerts_cancel
]
class TestThresholdCrossingAlertsCancel(unittest.TestCase):
    """
    Verify functionality of 'Cancel' button in TCA
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = Thresholdcrossingalerts()
        
    def test_thresholdcrossingalerts_cancel(self):
        self.step.genStep("get the original data")
        orig_table = self.page.tb.data()
        
        self.step.genStep("Change settings")
        new_cell = str(random.randint(1,100))
        ran_row = random.randint(1,len(orig_table))
        self.page.tb.set(row=ran_row, value=[None,None,None,new_cell])
        
        self.step.genStep('Click cancel button.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(5)
        
        self.step.genStep("Verify the data doesn't change in UI")
        exp_table = self.page.tb.data()
        assert_true(assertRecordsEqual(orig_table, exp_table))
        
        self.step.genStep("Verify the data equal to rest data")
        rest1 = applianceGet(RestURL.TCA_SYSTEM, 'no')
        rest_data = self.page.parseTCARest(rest1)
        assert_true(assertRecordsEqual(orig_table, rest_data))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

