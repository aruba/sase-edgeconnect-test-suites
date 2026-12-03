import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_refresh
]
class TestDateTimeTabRefresh(unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.dt_gms = DateTimeTabGms()
        menu = MenuGms()
        menu.open(self.dt_gms.menu_nav[0],self.dt_gms.menu_nav[1])
        tree = DynaTreeGms()
        tree.select(self.dt_gms.be.el['gms_tree']['link tree_root'])
        self.dt_gms.waitProgressBarInvisiable()
        self.gms_win = Sel().getCurrentWindow()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.app_wins = []
        self.dt_apps = []
        for sp in self.sps:
            app_win = Sel().openNewWindow()
            self.app_wins.append(app_win)
            Sel().switchWindow(app_win)
            assert_true(LoginAp(sp).login())
            self.dt_apps.append(DateTimeAp())
        
    def __setDateTime(self, servers, timezone='UTC'):
        self.step.genStep('Set appliance datetime. Timezone: %s. Servers: %s' %(timezone, servers))
        for n, app_win in enumerate(self.app_wins):
            Sel().switchWindow(app_win)
            if timezone != 'UTC':
                timezone = random.choice(self.dt_apps[n].be.select(ui_name=self.dt_apps[n].els['select def_timezone']).options)
            self.dt_apps[n].be.select(ui_name=self.dt_apps[n].els['select def_timezone']).set(timezone)
            self.dt_apps[n].be.radiobutton(ui_name=self.dt_apps[n].els['radiobutton def_ntp'], ignore_hidden=True).set()
            self.dt_apps[n].tb.delete()
            for server in servers[n]:
                self.dt_apps[n].be.button(ui_name=self.dt_apps[n].els['button def_add']).click()
                self.dt_apps[n].tb.set(value=[server, ''])
            if servers[n] == []:
                self.dt_apps[n].be.radiobutton(ui_name=self.dt_apps[n].els['radiobutton def_manual'], ignore_hidden=True).set()
            self.dt_apps[n].be.button(ui_name=self.dt_apps[n].els['button apply']).click()
            self.dt_apps[n].waitWaitingDialogInvisiable()
        time.sleep(10)
    
    def __verifyDateTime(self):
        self.step.genStep('Click Refresh button')
        Sel().switchWindow(self.gms_win)
        self.dt_gms.be.button(ui_name=self.dt_gms.el['button def_refresh']).click()
        self.dt_gms.waitProgressBarInvisiable()
        self.step.genStep('Verify the refresh msg after clicking button')
        assert_false(self.dt_gms.be.text(ui_name=self.dt_gms.el['text refresh_min_msg']).is_existed())
        self.step.genStep('Verify datetime data in the table')
        rest1 = self.dt_apps[0].parseDateTimeRest(other_app='no')
        rest2 = self.dt_apps[0].parseDateTimeRest(other_app='yes')
        web_data = self.dt_gms.tb.data(columns=[self.dt_gms.el['table appliance_name'],self.dt_gms.el['table time_zone'],self.dt_gms.el['table enable_ntp'],self.dt_gms.el['table ntp_server']])
        self.step.genInfo('Web: %s. Rest: %s' % (web_data,[rest1, rest2]))
        for n, rest in enumerate([rest1, rest2]):
            web = [x for x in web_data if x[0] == self.sps[n]['name'].upper()]
            assert_equal(web[0][1], rest['zone'])
            assert_equal(web[0][2], rest['ntp'])
            for entry in rest['server']:
                server = "%s(Version %s)" % (entry[0], entry[1])
                assert_true(server in web[0][3])
    
    def test_DateTimeTabRefresh(self):
        self.step.genStep('Verify the refresh msg before sleep')
        Sel().switchWindow(self.gms_win)
        self.dt_gms.be.button(ui_name=self.dt_gms.el['button def_refresh']).click()
        self.dt_gms.waitProgressBarInvisiable()
        self.step.genStep('Sleep 2 minutes')
        time.sleep(120)
        self.step.genStep('Verify the refresh msg after sleep')
        assert_true(self.dt_gms.be.text(ui_name=self.dt_gms.el['text refresh_min_msg']).is_displayed())
        
        self.__setDateTime(servers=[genIpAddr(qty=3),genIpAddr(qty=3)], timezone='random')
        self.__verifyDateTime()
        self.__setDateTime(servers=[[],[]], timezone='random')
        self.__verifyDateTime()
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_win)
            LogoutGms().logout()
            self.__setDateTime(servers=[self.drive_data["ntp_server"],self.drive_data["ntp_server"]])
            for app_win in self.app_wins:
                Sel().switchWindow(app_win)
                LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
