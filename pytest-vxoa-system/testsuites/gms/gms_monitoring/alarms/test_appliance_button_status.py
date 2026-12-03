import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.alarmTC_16,
    pytest.mark.skip()
]
class TestAppHistoryViewButtonStatus(unittest.TestCase):
    """
    Verify that ""Select All"", ""Ack"", ""UnAck"" and ""Clear" buttons are disabled for Appliance Historical Alarm"
    author:wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.alarmtab = AlarmTab()
        menu = Menu()
        menu.open(self.alarmtab.menu_nav[0],self.alarmtab.menu_nav[1])
        tabnav = TabNav()
        tree = DynaTree()
        tabnav.switch(self.alarmtab.menu_nav[1])
        appname = tree.getAppIPName()
        appliancename = appname[0][0] + " (" + appname[0][1] + ")"
        tree.select(appliancename)
        self.historyview = self.drive_data["alarm_tab_history_view"][0]

    def test_appHistoryViewButtonStatus(self):
        self.step.genStep("Switch to the history view of appliance alarm.")
        self.alarmtab.be.button(ui_name=self.alarmtab.el['button appliance']).click(1)
        self.alarmtab.be.button(ui_name=self.alarmtab.el['button history']).click(1)
        self.step.genStep("Check the buttons status.")
        for btn in [self.alarmtab.el['button select_all'],self.alarmtab.el['button ack'],self.alarmtab.el['button unack'],self.alarmtab.el['button clear']]:
            self.step.genInfo("Check the '%s' button is disabled." % btn)
            assert_false(self.alarmtab.be.button(ui_name=btn).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
