import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_invalid_time
]
class TestDateTimeInvalidTime(unittest.TestCase):
    """
    Verify the message is correct when applying invalid time. 
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_DateTimeInvalidTime(self):
        dt = DateTime()
        self.step.genStep("Select the Manual mode.")
        dt.be.radiobutton(ui_name=dt.els['radiobutton def_manual'], ignore_hidden=True).set(True)
        global_msg = dt.be.icon(attr=dt.be.el['common_element']['icon global_msg'])
        
        neg_vals = negValue(valid_type="number", valid_range=[0,0])
        neg_vals.extend(self.drive_data['invalid_time'])
        for neg in neg_vals:
            self.step.genStep("Testing invalid value: %s" % neg)
            dt.be.inputbox(ui_name=dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=dt.els['section date_time']).set(neg)
            self.step.genStep("Verify validation message")
            assert_true(global_msg.is_displayed())
            assert_equal(global_msg.text, dt.els['text invalid_time'])
            self.step.genStep("Verify Apply and Cancel buttons")
            assert_false(dt.be.button(ui_name=dt.els['button apply']).is_enabled())
            assert_true(dt.be.button(ui_name=dt.els['button cancel']).is_enabled())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
