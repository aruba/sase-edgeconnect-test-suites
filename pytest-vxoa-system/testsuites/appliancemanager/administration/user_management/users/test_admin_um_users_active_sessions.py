import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.usermanagement,
    pytest.mark.test_admin_um_users_active_sessions
]
class TestAdminUsersActiveSessions(unittest.TestCase):
    """
    Verify the data of 'Active Sessions' table is correct
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_adminUsersActiveSessions(self):
        self.step.genStep("Get active sessions from WebUI.")
        time.sleep(30)
        usr = AdminUMUsers()
        time.sleep(5)
        actual_result = usr.tb.data(columns=[usr.el['table as_user_name'], usr.el['table as_line'], usr.el['table as_from']])
        actual_result = [x for x in actual_result if x[0]]
        self.step.genStep("Get active sessions from REST.")
        rd = applianceGet(RestURL.USERS)
        expect_result = [[sess['username'], sess['port'], sess['remote_host']] for sess in list(rd['sessions'].values())]
        if 'logins' in list(rd.keys()):
            expect_result_pts = [[sess['username'], sess['tty'], sess['remote_host']] for sess in list(rd['logins'].values())]
            expect_result.extend(expect_result_pts)
        expect_result = [x for x in expect_result if x[0]]
        self.step.genStep("Verify that the data of 'Active Sessions' table is the same as the output of REST.")
        assert_true(assertRecordsEqual(expect_result, actual_result))
        assert_equal(len(expect_result), len(actual_result)+1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
