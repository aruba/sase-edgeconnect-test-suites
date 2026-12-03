import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.login,
    pytest.mark.loginTC_01
]
class TestLogin(unittest.TestCase):
    """
    Verify user can login with correct username and password, then can logout.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        
    def test_login(self):
        login = Login()
        self.step.genStep("Login GMS Server with correct username and password.")
        assert_true(login.login())
        
        self.step.genStep("Gets the current gms server brief info from jsonrpc_unittest.php.")
        jsonrpc_result = getGmsRestSession(GmsRestURL.GMSSERVER_INFO)
        self.step.genInfo(jsonrpc_result)
        
        self.step.genStep("Gets the current gms server brief info from GMS Server website.")
        gms_web_result = login.getbriefInfo()
        self.step.genInfo(gms_web_result)
        #Compare hostname
        self.step.genStep("Verify that the hostname is correct.")
        self.step.genInfo("The expected result is %s, the actual result is %s" % (jsonrpc_result["hostName"],gms_web_result["Name"]))
        assert_true(assertRecordsEqual(jsonrpc_result["hostName"],gms_web_result["Name"]))
        #Compare IP
        self.step.genStep("Verify that the IP is correct.")
        self.step.genInfo("The expected result is %s, the actual result is %s" % (jsonrpc_result["host"],gms_web_result["IP"]))
        assert_true(assertRecordsEqual(jsonrpc_result["host"],gms_web_result["IP"]))
        #Compare release version
        self.step.genStep("Verify that the release version is correct.")
        self.step.genInfo("The expected result is %s, the actual result is %s" % (jsonrpc_result["release"],gms_web_result["Release"]))
        assert_true(assertRecordsEqual(jsonrpc_result["release"].split()[-1],gms_web_result["Release"]))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

