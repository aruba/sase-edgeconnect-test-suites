import pytest
from api.common.gms_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_neg_link_display_limit
]
class TestNegLinkDisplayLimit(unittest.TestCase):
    """
    Verify that the acceptable characters and function keys in "Link Display Limit" field.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        time.sleep(10)
    def test_neglinkDisplayLimitField(self):
        topology = Topology()
        menu = Menu()
        menu.open(topology.menu_nav[0],topology.menu_nav[1])
        topology.openSettingsContainer()
        
        #Check both alphabets and special characters are ignored.
        self.step.genStep("Type all alphabets and special characters in the 'Link Display Limit' field.")
        char = genRandomChar()
        topology.setLinkLimit(char)
        self.step.genStep("Check the all alphabets and special characters are ignored.")
        assert_true(topology.getLinkLimitValue() == "")

        #Check TAB key is allowed.
        self.step.genStep("Press 'TAB' key.")
        assert_true(topology.chkTabKeyAvail())
        
        #Check HOME key and DELETE key are allowed.
        self.step.genStep("Set the limit value as 123.")
        topology.setLinkLimit(key_value=123)
        self.step.genStep("Press 'HOME' key then press 'DELETE' key.")
        topology.setLinkLimit(func_key="HOME")
        topology.setLinkLimit(func_key="DELETE")
        self.step.genStep("Check both 'HOME' key and 'DELETE' key are accepted.")
        assert_true(topology.getLinkLimitValue() == "23")
        
        #Check END key and BACKSPACE key are allowed.
        self.step.genStep("Press 'END' key then press 'BACKSPACE' key.")
        topology.setLinkLimit(func_key="END")
        topology.setLinkLimit(func_key="BACK_SPACE")
        self.step.genStep("Check both 'END' key and 'BACKSPACE' key are accepted.")
        assert_true(topology.getLinkLimitValue() == "2")
        
        #Check ARROW-LEFT key is allowed.
        self.step.genStep("Set the limit value as 123.")
        topology.setLinkLimit(key_value=123)
        self.step.genStep("Press 'ARROW-LEFT' key then press 'BACKSPACE' key.")
        topology.setLinkLimit(func_key="LEFT")
        topology.setLinkLimit(func_key="BACK_SPACE")
        self.step.genStep("Check 'ARROW-LEFT' key is accepted.")
        assert_true(topology.getLinkLimitValue() == "13")
        
        #Check ARROW-RIGHT key is allowed.
        self.step.genStep("Press 'ARROW-RIGHT' key then press 'BACKSPACE' key.")
        topology.setLinkLimit(func_key="RIGHT")
        topology.setLinkLimit(func_key="BACK_SPACE")
        self.step.genStep("Check 'ARROW-RIGHT' key is accepted.")
        assert_true(topology.getLinkLimitValue() == "1")
        
        #Check 'Ctrl + A' combination key is allowed.
        self.step.genStep("Set the limit value as 123.")
        topology.setLinkLimit(key_value=123)
        self.step.genStep("Press 'Ctrl + A' combination key then press 'BACKSPACE' key.")
        topology.setLinkLimit(func_key="CONTROL", key_value="a")
        topology.setLinkLimit(func_key="BACK_SPACE")
        self.step.genStep("Check 'Ctrl + A' combination key is accepted.")
        assert_true(topology.getLinkLimitValue() == "")
        
        #Check 'Shift' function key is allowed.
        self.step.genStep("Press 'Shift' function key then press alphabets '%s'." % char)
        topology.setLinkLimit(func_key="SHIFT", key_value=char)
        self.step.genStep("Check 'SHIFT' function key is accepted.")
        assert_true(topology.getLinkLimitValue() == "")

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
