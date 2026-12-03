import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.builtinapplicationstab,
    pytest.mark.test_built_in_applications_selecting_different_appliances
]
class TestbuiltinapplicationstabSelectingDifferentAppliances(unittest.TestCase):
    """
    sel-1358:Verfiy select appliance on 'Built-in Applications'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = BuiltinApplicationstab()
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_builtinapplicationstabSelectingDifferentAppliances(self):
        self.step.genStep("Select appliances A, compare with the table, it should show the data of appliance A, the UI data is equals to the rest data of appliance A")
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        ui_a_data = self.report.tb.data()
        rest_a_data = self.report.parseRest(applianceGet(RestURL.BUILTIN_APPS_PORTS,'no'))
        assert_true(assertRecordsEqual(ui_a_data, rest_a_data))

        self.step.genStep("Select appliances B, compare with the table, it should show the data of appliance B, the UI data is equals to the rest data of appliance B")
        self.tree.disselect("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        ui_b_data = self.report.tb.data()
        rest_b_data = self.report.parseRest(applianceGet(RestURL.BUILTIN_APPS_PORTS,'yes'))
        assert_true(assertRecordsEqual(ui_b_data, rest_b_data))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()