import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSMonitorUser,
    pytest.mark.monitoruser
]
class TestMonQoSMonitorUser(unittest.TestCase):
    """
    sel-666:Verify monitor user could access this page without error.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        self.page = MonQoS()
        self.ls_downloads = 'ls ~/Downloads/*.csv'
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.dscp_name = 'dscpStats.csv'
        self.tc_name = 'trafficClassStats.csv'
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def test_monQoSMonitorUser(self):
        self.step.genStep('Verify no error is displayed.')
        assert_false(self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).is_displayed())
        
        for view,exp_name in list({self.page.el['button def_dscp']:self.dscp_name, self.page.el['button def_tc']:self.tc_name}.items()):
            self.step.genStep('Switch to "%s".' % view)
            self.page.be.button(ui_name=view).click()
            self.page.waitWaitingDialogInvisiable()
            self.step.genStep('Click on button "%s".' % self.page.el['button def_download'])
            self.sel_session.execute(self.rm_downloads)
            self.page.be.button(ui_name=self.page.el['button def_download']).click(10)
            self.step.genStep('Verify file "%s" is downloaded.' % exp_name)
            act_name = os.path.basename(self.sel_session.execute(self.ls_downloads).split()[0])
            self.step.genInfo('Exp: %s, act: %s.' % (exp_name, act_name))
            assert_equal(exp_name, act_name)
            
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
