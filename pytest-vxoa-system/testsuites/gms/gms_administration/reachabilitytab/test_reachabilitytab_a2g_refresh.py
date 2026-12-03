import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_a2g_refresh
]
class TestReachabilitytabAppliancetoGMSsRefresh(unittest.TestCase):
    """
    Verify 'Refresh' button works correctly in Reachability 'Appliance to GMSs' Report.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = ReachabilityTab(False)
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.spsession = None
        
    def test_ReachabilitytabAppliancetoGMSsRefresh(self):
        self.tree.select(self.tree.el['link tree_root'])
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_app2gms'])
        self.report.be.button(ui_name=self.report.el['button def_app2gms']).click(1)
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_true(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_displayed())
        
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_false(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_existed())
        
        self.step.genStep('Verify the UI report data is consistent with Rest API')
        self.ui_rep = self.report.tb.data()
        rest1 = applianceGet(self.report.rest, other_app='no')
        rest2 = applianceGet(self.report.rest, other_app='yes')
        rest_config = [[self.app1['name'].upper(),rest1],[self.app2['name'].upper(),rest2]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
        #Reboot appliance B.
        self.tree.disselect(self.tree.el['link tree_root'])
        self.spsession = ApplianceSession(self.app2)
        self.step.genStep('Reboot appliance "%s (%s)".' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report.waitProgressBarInvisiable()
        self.menu.open(self.menu.el['link administration'], self.menu.el['link mtn_reboot_shutdown'])
        rs = RebootShutdown()
        rs.be.radiobutton(ui_name=rs.el['radiobutton def_reboot'], section=rs.el['section reboot_shutdown_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'],section=rs.el['section reboot_shutdown_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section confirm_dialog']).click(2)
        self.tree.select(self.tree.el['link tree_root'])
        self.report.waitProgressBarInvisiable()
        
        #Click on "Refresh" button and verify warning message like "Failed to get data from few appliances. [<redacted-ip>]" is displayed.
        exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()
        self.step.genStep('Click on "Refresh" button and verify warning message is displayed.')
        for i in range(10):
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitProgressBarInvisiable()
            msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
            if msg_bar.is_displayed():
                act_msg = msg_bar.text
                self.step.genInfo('Exp msg: %s, act msg: %s.' % (exp_msg, act_msg))
                assert_equal(exp_msg, act_msg)
                break
            time.sleep(3)
        if i == 9: assert_true(False, 'Msg "%s" is not displayed.' % exp_msg)
        
        #Verify the appliance B data is removed from APP UI report.
        self.step.genStep('Verify "%s (%s) data is removed from APP UI report."' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        exp_app_ui_rep = [x for x in self.ui_rep if self.app2['name'].upper() not in x]
        act_app_ui_rep = self.report.tb.data()
        self.step.genInfo('Exp app report: %s, act app report: %s.' % (exp_app_ui_rep, act_app_ui_rep))
        assert_true(assertRecordsEqual(exp_app_ui_rep, act_app_ui_rep))
        
    def tearDown(self):
        try:
            if self.spsession:
                session.waitForAppliancesToReboot([self.spsession])
                self.spsession.close()
                time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

