import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_04
]

class TestSoftwareVersionInfoFromDB(unittest.TestCase):
    """
    Verify the details of Software Version table is consistent with the data from GMS database
    author: yizhang
    """
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.svtab = SoftwareVersionTab()
        menu = Menu()
        menu.open(self.svtab.menu_nav[0], self.svtab.menu_nav[1])
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
       
    def test_softwareVersionInfoFromDB(self):
        self.step.genStep("Get software version table from DB")
        dbtable = self.svtab.parseNeConfig(selNeConfig(self.svtab.rest))
        self.step.genStep("Get software version report from WebUI")
        report = self.svtab.tb.data()
        self.step.genStep("Verify they are consistent: SV table from DB %s SV report from WebUI %s" % (dbtable, report))
        assert_true(assertRecordsEqual(dbtable, report))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
