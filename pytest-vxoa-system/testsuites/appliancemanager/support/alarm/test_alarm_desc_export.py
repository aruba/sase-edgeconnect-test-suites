import pytest
from api.common.apmgm_dependency import *
import csv,io

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.alarm,
    pytest.mark.test_alarm_desc_export
]
class TestAlarmDescExport(unittest.TestCase):
    """
    Verify alarm description will be exported when clicking alarm description menu.
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv").data
        assert_true(Login().login())
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        self.sel_session.execute(self.rm_downloads)

    def test_AlarmDescExport(self):
        self.report = AlarmDesc()
        time.sleep(3)
        file_name = 'Alarm Description.csv'
        ls_downloads = 'ls ~/Downloads/*.csv'
        cat_downloads = 'cat ~/Downloads/*.csv'
        file = self.sel_session.execute(ls_downloads)

        self.step.genStep('Verify a csv file is downloaded and the file name is correct.')
        act_fname = os.path.basename(file)
        self.step.genInfo('Exp name: %s, Act name: %s.' % (file_name, act_fname))
        assert_equal(file_name, act_fname)

        self.step.genStep('Verify the file content is correct.')
        content = sorted(io.StringIO(self.sel_session.execute(cat_downloads)).buf.split("\r\n"))
        cvs_data = sorted([",".join(self.drive_data[x]) for x in self.drive_data])
        assert_true(cvs_data[0] in content)
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()