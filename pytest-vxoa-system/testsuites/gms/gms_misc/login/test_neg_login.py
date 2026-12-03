import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.login,
    pytest.mark.loginTC_02
]
class TestNegLogin(unittest.TestCase):
    """
    Login the GMS system with incorrect username and password.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        
    def test_negLogin(self):
        login = Login()
        randomstr = genRandomChar("alphabet", 8)
        #Login GMS system with correct username and incorrect password.
        self.step.genStep("Login GMS system with correct username and incorrect password(%s)." % randomstr)
        assert_false(login.login(password=randomstr))

        #Login GMS system with incorrect username and correct password.
        self.step.genStep("Login GMS system with incorrect username(%s) and correct password." % randomstr)
        assert_false(login.login(username=randomstr))

        #Login GMS system with incorrect username and incorrect password.
        self.step.genStep("Login GMS system with incorrect username(%s) and incorrect password(%s)." % (randomstr,randomstr))
        assert_false(login.login(randomstr, randomstr))

    def tearDown(self):
        Sel().quit()
