import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_ifdown_ifup
]
class TestConfigRoutesTabIfdownIfup(unittest.TestCase):
    """
    vxoa-42110:check the default route page after login to wanem,ifdown or ifup the nexthop
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_ifdown_ifup(self):
        self.page = ConfRoutesTab()
        self.step.genStep("get the status about it")
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table state']],included=True)
        assert_true('Down' not in self.ui_rep)
        self.step.genStep("login to wanem")
        self.wansession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        ip_nexthop= self.tb_para['WANEM_DPIP1']
        self.cmd1 = "ifdown eth1"
        self.cmd2="ifup eth1"
        
        self.wansession.execute(self.cmd1)
        time.sleep(150)
        self.page.scrollPage('home')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(ip_nexthop)
        get_ui_status = self.page.tb.data(columns=[self.page.el['table state']],included=True)
        self.step.genInfo('VXOA UI data: %s' % get_ui_status)
        assert_equal([['DOWN']], get_ui_status)
        
        self.step.genStep("run ifup")
        self.wansession.execute(self.cmd2)
        time.sleep(100)
        self.page.scrollPage('home')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'],section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set(ip_nexthop)
        up_status = self.page.tb.data(columns=[self.page.el['table state']],included=True)
        assert_equal([['UP']], up_status)
        
    def tearDown(self):
        try:
            self.wansession.execute(self.cmd2)
            self.wansession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
