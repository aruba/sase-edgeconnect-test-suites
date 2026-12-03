import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_app_refresh
]
class TestActiveSessionsAppRefresh(unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh"  buttons.
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(False)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.init()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.exp_msg = self.report.el['text fail_to_get_data']
  
    def before(self):
        self.step.genStep("click Appliance button first")
        self.report.be.button(ui_name=self.report.el['button def_app']).click(2)
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=self.report.el['table idle'],included=False)
             
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        rest1 = applianceGet(self.report.rest, other_app='no')
        rest2 = applianceGet(self.report.rest, other_app='yes')
        rest_config = [[self.app1['name'].upper(),rest1],[self.app2['name'].upper(),rest2]]
        self.step.genStep("get the rest data firstly")
        self.step.genInfo(rest_config)
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.step.genInfo(self.ap_rst)
        
    def test_ActiveSessionsAppRefresh(self):
        self.before()
        self.tree.select(self.tree.el['link tree_root'])
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        #Click on "Refresh" button
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        #Verify the UI report data is consistent with GMS Rest data
        self.step.genStep('Verify the UI report data is consistent with GMS rest data.')
        
        self.getUIReport()
        self.getRest()
        ui_rep_orig = self.ui_rep
        self.step.genInfo('Rest data: %s, GMS UI data: %s.' % (self.ap_rst, self.ui_rep))
        assert_true(assertRecordsEqual(self.ap_rst, self.ui_rep))
        
        #Reboot appliance B.
        self.tree.disselect(self.tree.el['link tree_root'])
        self.step.genStep('Reboot appliance "%s (%s)".' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report.waitProgressBarInvisiable()
        rs = RebootShutdown()
        self.menu.open(rs.menu_nav[0],rs.menu_nav[1])

        rs.be.radiobutton(ui_name=rs.el['radiobutton def_reboot'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section confirm_dialog']).click(2)
        self.tree.select(self.tree.el['link tree_root'])
        self.report.waitProgressBarInvisiable()
        
        #Click on "Refresh" button and verify warning message is displayed.
        time.sleep(3)
        self.step.genStep('Click on "%s" button and verify warning message "%s" is displayed.' % (self.report.el['button def_refresh'],self.exp_msg))
        for i in range(10):
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
            self.report.waitProgressBarInvisiable()
            msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
            if msg_bar.is_displayed():
                act_msg = msg_bar.text
                self.step.genInfo('Exp msg: %s, act msg: %s.' % (self.exp_msg, act_msg))
                assert_equal(self.exp_msg, act_msg)
                break
            time.sleep(3)
        if i == 9: assert_true(False, 'Msg "%s" is not displayed.' % self.exp_msg)
        
        #Verify the appliance B data is removed from APP UI report.
        self.step.genStep('Verify "%s (%s) data is removed from APP UI report."' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        exp_app_ui_rep = [x for x in ui_rep_orig if self.app2['name'].upper() not in x]
        self.getUIReport()
        act_app_ui_rep = self.ui_rep
        self.step.genInfo('Exp app report: %s, act app report: %s.' % (exp_app_ui_rep, act_app_ui_rep))
        assert_true(assertRecordsEqual(exp_app_ui_rep, act_app_ui_rep))
        
        time.sleep(100)
        #Click on "Refresh" button again.
        self.step.genStep('Click on "Refresh" button again.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        
        #Verify the GMS UI report data is consistent with the original data.
        self.step.genStep('Verify the GMS UI report data is consistent with the original data.')
        self.getUIReport()
        self.getRest()
        self.step.genInfo('Current GMS UI report: %s, Rest report: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
