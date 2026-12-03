import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_AuditLogsUserRole,
    pytest.mark.userrole
]

class TestAuditLogsUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Audit Logs.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.alt = AuditlogsTab()
        self.init_el = self.alt.be.el['initialization']
        self.common_el = self.alt.be.el['common_element']
        self.login = Login()
        self.ls_downloads = 'ls ~/Downloads/*.csv'
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.query_time = 'date +"%F %T"'
        self.time_fmt = '%Y-%m-%d %H:%M:%S'
        self.file_name = 'AuditLogReport.csv'
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
    
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.alt.menu_nav[0],self.alt.menu_nav[1])
        
        self.step.genStep('Verify record count can be changed by this user "%s".' % user)
        wait_time = 7
        self.alt.be.inputbox(ui_name=self.alt.el['inputbox def_rec_count']).set(2)
        time.sleep(wait_time)
        self.alt.be.button(ui_name=self.alt.el['button def_pause']).click(0.5)
        assert_equal(2, len(self.alt.tb.data()))
        
        #if user == self.init_el['text mgmt_user']:
        self.step.genStep('Verify table content can be exported by this user.')
        self.sel_session.execute(self.rm_downloads)
        self.alt.be.button(ui_name=self.alt.el['button def_export']).click(20)
        files = self.sel_session.execute(self.ls_downloads).split()
        raw_time = self.sel_session.execute(self.query_time)
        self.exp_time = datetime.strptime(raw_time, self.time_fmt)
        assert_equal(len(files), 1)
        act_fname = os.path.basename(files[0])
        exp_fname = datetime.strftime(self.exp_time, self.file_name)
        self.step.genInfo('Exp name: %s, Act name: %s.' % (exp_fname, act_fname))
        assert_equal(exp_fname, act_fname)
        #else:
            #self.step.genStep('Verify table content can not be exported by this user.')
            #self.alt.be.button(ui_name=self.alt.el['button def_export']).click(20)
            #assert_true(self.alt.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            #Logout().logout()
    
    def test_AuditLogsUserRole(self):
        self.step.genStep("Login GMS via monitor user.")
        self.__verify(self.init_el['text mon_user'])
        Logout().logout()
        
        self.step.genStep("Login GMS via management user.")
        self.__verify(self.init_el['text mgmt_user'])
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
