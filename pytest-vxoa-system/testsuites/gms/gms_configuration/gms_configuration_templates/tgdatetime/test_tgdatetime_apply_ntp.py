import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdatetime,
    pytest.mark.test_tgdatetime_apply_ntp
]
class TestTGDateTimeApplyNtp(unittest.TestCase):
    """
    Verify Date/Time template with 'NTP Time Synchronization' can be applied to appliances.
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
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.sps_window = []
        self.dts = []
        
    def __set_ntp_and_apply(self, add):
        Sel().switchWindow(self.gms_window)
        self.step.genStep("On GMS, configure a template with ntp settings")
        self.ntp_entries = []
        self.tg.be.radiobutton(ui_name=self.el['radiobutton ntp'], ignore_hidden=True).set(True)
        for i in (1,2,3):
            ip = genIpAddr()[0]
            if add:
                self.tg.be.button(ui_name=self.el['button add']).click()
                ip_version = [ip, '3']
                self.tg.tb.set(value=ip_version)
            else:
                ip_version = [ip, '4']
                self.tg.tb.set(row=i, value=ip_version)
            self.ntp_entries.append(ip_version)
        self.step.genStep("On GMS, apply defined template to all appliances")
        apply_msg = self.tg.applyTemp(self.template)
        assert_equal(self.el['text apply_msg'], apply_msg[self.sps[0]['name'].upper()][self.template])
        assert_equal(self.el['text apply_msg'], apply_msg[self.sps[1]['name'].upper()][self.template])
        
    def __verify_settings(self):
        self.step.genStep("On appliance, verify time settings")
        for num, dt in enumerate(self.dts):
            Sel().switchWindow(self.sps_window[num])
            Sel().refresh()
            time.sleep(5)
            timezone = dt.be.select(ui_name=dt.els['select def_timezone']).value
            self.step.genInfo("Appliance timezone: %s" % timezone)
            assert_equal(timezone, 'UTC')
            assert_true(dt.be.radiobutton(ui_name=dt.els['radiobutton def_ntp'], ignore_hidden=True).value)
            dt_table = dt.tb.data(columns=[dt.els['table hdr_server'],dt.els['table hdr_version']])
            self.step.genInfo("Expected table: %s. Actual table: %s." % (self.ntp_entries, dt_table))
            assert_true(assertRecordsEqual(self.ntp_entries, dt_table))
    
    def test_TGDateTimeApplyNtp(self):
        for num, sp in enumerate(self.sps):
            win = Sel().openNewWindow()
            Sel().switchWindow(win)
            self.sps_window.append(win)
            self.step.genStep("Login to appliance %s" % sp['name'])
            LoginAp(sp).login()
            dt = DateTimeAp()
            self.step.genStep("On appliance %s, configure time zone and manual type" % sp['name'])
            timezones = dt.be.select(ui_name=dt.els['select def_timezone']).options
            timezones.remove('UTC')
            timezone = random.choice(timezones)
            dt.be.select(ui_name=dt.els['select def_timezone']).set(timezone)
            dt.be.radiobutton(ui_name=dt.els['radiobutton def_manual'], ignore_hidden=True).set(True)
            dt.be.button(ui_name=dt.els['button apply']).click()
            dt.waitWaitingDialogInvisiable()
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
        
        self.__set_ntp_and_apply(add=True)
        self.__verify_settings()
        
        self.__set_ntp_and_apply(add=False)
        self.__verify_settings()
        
    def tearDown(self):
        try:
            for num, dt in enumerate(self.dts):
                Sel().switchWindow(self.sps_window[num])
                dt.be.radiobutton(ui_name=dt.els['radiobutton def_ntp'], ignore_hidden=True).set(True)
                dt.tb.delete()
                dt.be.button(ui_name=dt.els['button def_add']).click()
                dt.tb.set(value={dt.els['table hdr_server']: self.ntp_server})
                dt.be.button(ui_name=dt.els['button apply']).click()
                dt.waitWaitingDialogInvisiable()
                LogoutAp().logout()
            Sel().switchWindow(self.gms_window)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
