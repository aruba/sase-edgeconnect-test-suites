import pytest
import time
from api.common.gms_dependency import *
import session

logger = logging.getLogger(__name__)

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.systeminfotab,
    pytest.mark.test_appliance_name
]
class TestApplianceChangeName(unittest.TestCase):
    """
    Change the Appliance Name in the Virtual Appliance using the CLI
    and verify that it is updated in GMS
    author:xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tabnav = TabNav()
        self.tabreport = ApplianceTab()
        self.menu.open(self.tabreport.menu_nav[0], self.tabreport.menu_nav[1])
        self.tabnav.switch(self.tabreport.menu_nav[1])
        self.tree = DynaTree()
        self.tree.select(self.drive_data["tree_root"][0])
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.checktimes = 30
        self.interval = 10

    def __checkName(self, name, checktimes, interval):
        """
        Check if name shown in tree view repeatedly
        name: appliance's name to be checked
        checktimes: repeat times
        interval: interval between checks
        return: True/False
        """
        i = 0
        changed = False
        while i < checktimes:
            logger.info("Checking name changing: %d times" % (i + 1))
            for ipname in self.tree.getAppIPName():
                if name in ipname:
                    changed = True
                    break
            if changed:
                break
            i += 1
            time.sleep(interval)
        if not changed:
            logger.info("It took too long for new name shown")
        return changed

 
    def test_applianceChangeName(self):
        names_orig_tree = [[x[1]] for x in self.tree.getAppIPName()]
        reports = self.tabreport.tb.data()
        names_orig_tab = selColumns(reports, self.drive_data["name_columes"])
        assert_true(assertRecordsEqual(names_orig_tree, names_orig_tab))

        self.step.genStep("Changing appliance's hostname")
        self.sp1_session = ApplianceSession(self.sps[0])
        newname = (self.sps[0]["name"] + self.drive_data["name_postfix"][0]).upper()
        changeAppliancesName(self.sp1_session, newname)

        logger.info("Hostname changed, waiting and refreshing page")
        assert_true(self.__checkName(newname, self.checktimes, self.interval))
        
        Sel().refresh()
        self.step.genStep("Verify new name are shown in newtork tree and appliance tab")
        appliance_1 = self.sps[0]["mgmt_addr"] + " (" + newname + ")" 
        self.tree.select(appliance_1)
        Sel().refresh()
        name_new_tree = [[x[1]] for x in self.tree.getAppIPName()]
        report_new = self.tabreport.tb.data()
        name_new_tab = selColumns(report_new, self.drive_data["name_columes"])
        assert_true(assertRecordsEqual(name_new_tree, name_new_tab))
                    
    def tearDown(self):
        
        try:
            self.sp1_session = ApplianceSession(self.sps[0])
            changeAppliancesName(self.sp1_session, self.sps[0]["name"].upper())
            self.__checkName(self.sps[0]["name"].upper(), self.checktimes, self.interval)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
