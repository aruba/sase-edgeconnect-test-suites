import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.interfaces,
    pytest.mark.test_interfaces_validation
]
class TestInterfacesValidation(unittest.TestCase):
    """
    Input validation for 'IP Address/Mask' and 'MTU' columns in Interfaces page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_InterfacesValidation(self):
        inf = ConfInterfaces()
        name = self.drive_data["interfaces_name"][3]
        time.sleep(1)
        self.step.genStep("Input an invalid value to MTU column.")
        inf.htb.select(row=name, column=inf.el['table mtu'])
        neg_values = negValue("number", [700,9000])
        for neg_val in neg_values:
            self.step.genInfo("Invalid value: %s" % neg_val)
            inf.be.inputbox(ui_name=name).set(neg_val)
            if type(neg_val) is int or neg_val == '\ue003':
                assert_equal(inf.be.icon(attr=inf.be.el['common_element']['icon global_msg']).text, inf.el["text invalid_mtu_range"])
            else:
                assert_equal(inf.be.icon(attr=inf.be.el['common_element']['icon global_msg']).text, inf.el["text invalid_mtu_integer"])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
