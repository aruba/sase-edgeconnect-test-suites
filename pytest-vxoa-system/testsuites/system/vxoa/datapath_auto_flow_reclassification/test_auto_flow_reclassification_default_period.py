import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_auto_flow_reclassification_default_period
]
class TestAutoFlowReclassificationDefaultPeriod(TestCase):
    """
    VXOA-27035: Verify Auto Flow Re-classify period is 60 seconds by default
    author: yye
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())

    def test_AutoFlowReclassificationDefaultPeriod(self):
        """
        run cli: 'show running-config',check the line 'system auto-policy-lookup interval 60' is included.
        """
        for i in range(30):
            self.step.genInfo('Loop [%s]----Check the default Auto Flow Re-classify period settings on SPA is %s' % ((i),self.drive_data['defaultPeriod'][0]))
            response = self.spsession.execute('show running-config full')
            exp_line = 'system auto-policy-lookup interval %s' % self.drive_data['defaultPeriod'][0]
            if exp_line in response :
                break
            else:
                self.step.genInfo('Sleep 10s and recheck the result')
                time.sleep(10)
        assert_true(exp_line in response)

    def tearDown(self):
        try:
            pass
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass


