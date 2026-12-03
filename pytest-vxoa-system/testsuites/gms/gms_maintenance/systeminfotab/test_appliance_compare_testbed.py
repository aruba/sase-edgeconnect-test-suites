import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.systeminfotab,
    pytest.mark.test_appliance_compare_testbed
]
class TestCompareApplianceToTestbed(unittest.TestCase):
    """
    Verify that Appliances displayed in the GMS are same as in the Test bed Mgt Database
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tree.select(self.drive_data["tree_root"][0])

    def test_compareApplianceToTestbed(self):
        self.step.genStep("Get appliances information from Web UI")
        ipname_from_tree = self.tree.getAppIPName()
        self.step.genStep("Get appliances information from Testbed")
        sps = GmsTestGlobals.getTestbed().SPs()
        testbed_records = []
        for sp in sps:
            testbed_records.append([sp["mgmt_addr"], sp["name"].upper()])
        self.step.genStep("Verify appliances information")
        self.step.genInfo("Web UI: %s . Testbed: %s)" %(ipname_from_tree, testbed_records))
        assert_true(assertRecordsEqual(ipname_from_tree, testbed_records))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
