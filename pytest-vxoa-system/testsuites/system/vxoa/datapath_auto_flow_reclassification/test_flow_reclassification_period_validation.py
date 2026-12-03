import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_period_validation
]
class TestFlowReclassificationPeriodValidation(TestCase):
    """
     VXOA-27036: Verify flow re-classify period from 1 sec to 65535 seconds
    author: yye
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())

    def configFlowReclassificationPeriod(self):
        cmd = 'system auto-policy-lookup interval %s' % self.periodValue
        response = self.spsession.execute(cmd)
        return response

    def test_FlowReclassificationPeriodValidation(self):
        # Run CLI 'system auto-policy-lookup interval Num',the Num is less than 0, get an invalid message.
        self.periodValue=negValue("number", [0,0])[0]
        self.step.genStep("set the period to %s which is less than 0,get an invalid messge" % self.periodValue)
        response=self.configFlowReclassificationPeriod()
        exp_result = self.drive_data['invalidMsg'][0] % self.periodValue
        assert_true(exp_result in response)

        # Run CLI 'system auto-policy-lookup interval Num',the Num is greater than 65535, get an invalid message.
        self.periodValue=negValue("number", [65535,65535])[1]
        self.step.genStep("set the period to %s which is greater than 65535,get an invalid messge" % self.periodValue)
        response=self.configFlowReclassificationPeriod()
        exp_result = self.drive_data['invalidMsg'][0] % self.periodValue
        assert_true(exp_result in response)

        #Run CLI 'system auto-policy-lookup interval Num',the Num is a character, get an invalid message.
        self.periodValue=genRandomChar("alphabet",1)
        self.step.genStep("set the period to %s which is a character,get an invalid messge" % self.periodValue)
        response=self.configFlowReclassificationPeriod()
        exp_result = self.drive_data['invalidMsg'][1]
        assert_true(exp_result in response)

        # Run CLI 'system auto-policy-lookup interval ', get an invalid message.
        self.periodValue=""
        self.step.genStep("set the period to null,get an invalid messge")
        response=self.configFlowReclassificationPeriod()
        exp_result = self.drive_data['invalidMsg'][2]
        assert_true(exp_result in response)

        # Run CLI 'system auto-policy-lookup interval Num',the Num is a specific character, get an invalid message.
        self.periodValue=genRandomChar("spec_char", 1)
        for i in range(10):
            if self.periodValue == '\\' or self.periodValue == '?' or self.periodValue == '':
                self.step.genInfo('periodvalue is %s,regenerate a sepcific char:' % self.periodValue)
                self.periodValue = genRandomChar("spec_char", 1)
            else:
                break
        self.step.genStep("set the period to %s which is specific character,get an invalid messge" % self.periodValue)
        response=self.configFlowReclassificationPeriod()
        exp_result = self.drive_data['invalidMsg'][1]
        assert_true(exp_result in response)

        #  	Run CLI 'system auto-policy-lookup interval Num',the Num is between 1~65535
        self.periodValue=random.randint(1,65535)
        self.step.genStep("set the period to %s which is between 1~65535" % self.periodValue)
        response=self.configFlowReclassificationPeriod()
        self.step.genStep("Run 'show running-config' to check the configuration is work")
        response2 = self.spsession.execute('show running-config')
        exp_line = 'system auto-policy-lookup interval %s' % self.periodValue
        self.step.genStep("Verify '%s' in show running-config" % exp_line)
        assert_true(exp_line in response2)


    def tearDown(self):
        try:
            self.step.genStep("Restore the setting" )
            self.spsession.execute('system auto-policy-lookup interval %s' % self.drive_data['defaultPeriod'][0])
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass


