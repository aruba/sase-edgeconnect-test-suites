import pytest
from api.common.apmgm_dependency import *
import time

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.currentflowsTC_07,
    pytest.mark.skip()
]
class TestFltFlowStarted(unittest.TestCase):
    """
    Verify the filters for 'Flow Started'
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.cf = CurrentFlows()
        
    def __verifyFlows(self, tb):
        for i, btn in enumerate([self.cf.el['button def_active'], self.cf.el['button def_act_last_5m'], self.cf.el['button def_start_last_5m']]):
            self.step.genStep("Click '%s' button and verify table" % btn)
            self.cf.be.button(ui_name=btn).click(5)
            self.cf.be.button(ui_name=self.cf.el['button def_refresh']).click(2)
            entry = self.cf.data()
            if tb[i]:
                assert_true(entry)
            else:
                assert_false(entry)
        
    def test_FltFlowStarted(self):
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.cf.verifyCurrFlowsCount())
        self.step.genStep("Generate a flow")
        self.tgnfos = createAllTgInfos()
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        assert_true(self.cf.verifyCurrFlowsCount(expected=1))
        self.step.genStep("In 5 minutes: veirfy the flow")
        self.__verifyFlows([True, True, True])
        self.step.genStep("Wait for 5 minutes...")
        time.sleep(300)
        self.step.genStep("After 5 minutes: veirfy the flow")
        self.__verifyFlows([True, True, False])
        self.step.genStep("Stop the flows: veirfy the flow")
        abortSshLogin(self.tgnfos[0])
        time.sleep(15)
        self.__verifyFlows([False, True, False])
        
    def tearDown(self):
        try:
            abortSshLogin(self.tgnfos[0])
            clearAllTgInfos(self.tgnfos)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
