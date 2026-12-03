import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test,
    pytest.mark.test_show_running_config_full
]
class test_show_running_config_full(FlowsHelpers, TestCase):
    """
    VXOA-73240 : "show running config full" command caused an internal error
    TE-1275
    author: Vasundhara
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_show_running_config_full(self):
        for i in range(0, len(self.sps)):
            self.step.genStep("Check show running-config for appliance %s" % self.sps[i]['name'])
            result = self.spsessions[i].execute("show running-config full")
            assert_false("% An internal error occurred." in result)
            assert_false("Error" in result)

    def tearDown(self):
        pass
