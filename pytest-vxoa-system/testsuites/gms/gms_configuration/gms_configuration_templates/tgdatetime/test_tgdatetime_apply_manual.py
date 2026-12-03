import pytest
from api.common.gms_apmgm_dependency import *
import session
import time, calendar

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdatetime,
    pytest.mark.test_tgdatetime_apply_manual,
    pytest.mark.sanity_test
]
class TestTGDateTimeApplyManual(unittest.TestCase):
    """
    Verify Date/Time template with 'Manual' can be applied to appliances.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.ntp_server = self.drive_data["ntp_server"][0]
        assert_true(LoginGms().login())
        self.gms_window = Sel().getCurrentWindow()
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el['gms_templates']
        self.el = self.tg.be.el['gms_templates_datetime']
        self.gmsshell = session.Gms_Shell(GmsTestGlobals.getGMSHost())
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.sps_window = []
        self.dts = []
        
    def __set_ntp(self, dt, timezone):
        dt.be.select(ui_name=dt.els['select def_timezone']).set(timezone)
        dt.be.radiobutton(ui_name=dt.els['radiobutton def_ntp'], ignore_hidden=True).set(True)
        dt.tb.delete()
        dt.be.button(ui_name=dt.els['button def_add']).click()
        dt.tb.set(value={dt.els['table hdr_server']: self.ntp_server})
        dt.be.button(ui_name=dt.els['button apply']).click()
        dt.waitWaitingDialogInvisiable()
        
    def __set_time(self):
        self.step.genStep("On appliance, configure an inaccuracy time (now time +2 hours)")
        err_timestamp = int(self.gmsshell.execute("date +%s")) + 7200
        ts_time = time.strftime("%H:%M:%S", time.gmtime(err_timestamp))
        for num, dt in enumerate(self.dts):
            Sel().switchWindow(self.sps_window[num])
            dt.be.inputbox(ui_name=dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=dt.els['section date_time']).set(ts_time)
            dt.be.button(ui_name=dt.els['button apply']).click()
            dt.waitWaitingDialogInvisiable()
        
    def __verify_settings(self):
        gms_time = int(self.gmsshell.execute("date +%s"))
        self.step.genStep("On appliance, verify time settings")
        for num, dt in enumerate(self.dts):
            Sel().switchWindow(self.sps_window[num])
            Sel().refresh()
            time.sleep(5)
            sps_datetime = dt.getSystemDatetime()
            sps_time_str = "%s %s" % (sps_datetime['date'], sps_datetime['time'])
            sps_time = calendar.timegm(time.strptime(sps_time_str, '%Y/%m/%d %H:%M:%S'))
            self.step.genInfo("GMS timestamp: %s. Appliance timestamp: %s." % (gms_time, sps_time))
            assert_true(abs(gms_time - sps_time) < 120)
            timezone = dt.be.select(ui_name=dt.els['select def_timezone']).value
            self.step.genInfo("Appliance timezone: %s." % timezone)
            assert_equal(timezone, 'UTC')
            assert_true(dt.be.radiobutton(ui_name=dt.els['radiobutton def_manual'], ignore_hidden=True).value)
    
    def __apply_template(self):
        self.step.genStep("On GMS, apply default template to all appliances")
        Sel().switchWindow(self.gms_window)
        apply_msg = self.tg.applyTemp(self.template)
        assert_equal(self.el['text apply_msg'], apply_msg[self.sps[0]['name'].upper()][self.template])
        assert_equal(self.el['text apply_msg'], apply_msg[self.sps[1]['name'].upper()][self.template])
    
    def test_TGDateTimeApplyManual(self):
        for num, sp in enumerate(self.sps):
            win = Sel().openNewWindow()
            Sel().switchWindow(win)
            self.sps_window.append(win)
            self.step.genStep("Login to appliance %s" % sp['name'])
            LoginAp(sp).login()
            dt = DateTimeAp()
            self.step.genStep("On appliance %s, configure time zone and ntp server" % sp['name'])
            timezones = dt.be.select(ui_name=dt.els['select def_timezone']).options
            timezones.remove('UTC')
            timezone = random.choice(timezones)
            self.__set_ntp(dt, timezone)
            self.dts.append(dt)
            
        Sel().switchWindow(self.gms_window)
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("On GMS, Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.template = self.tg_el["link tn_datetime"]
        self.step.genStep("On GMS, Switch to '%s' template" % self.template)
        self.tg.switchTemplate(self.template)
        self.step.genStep("On GMS, Select all appliances in the tree")
        tree = DynaTreeGms()
        self.all_apps = tree.getAppliances()
        tree.select(self.tg.be.el["gms_tree"]["link tree_root"])
        
        self.__apply_template()
        self.__verify_settings()
        
        self.__set_time()
        
        self.__apply_template()
        self.__verify_settings()
        
    def tearDown(self):
        try:
            self.gmsshell.close()
            for num, dt in enumerate(self.dts):
                Sel().switchWindow(self.sps_window[num])
                self.__set_ntp(dt, 'UTC')
                LogoutAp().logout()
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
