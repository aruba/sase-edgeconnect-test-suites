import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_g2a_refresh
]
class TestReachabilitytabGMStoAppliancesRefresh(unittest.TestCase):
    """
    Verify 'Refresh' button works correctly in Reachability 'GMS to Appliances' Report.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = ReachabilityTab()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.spsession = None
        
    def test_ReachabilitytabGMStoAppliancesRefresh(self):
        self.tree.select(self.tree.el['link tree_root'])
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_true(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_displayed())
        
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_false(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_existed())
        
        self.step.genStep('Verify the UI report data is consistent with GMS Database')
        self.gms_db = selReachability()
        self.ui_rep = self.report.tb.data(columns="", included=False)
        self.step.genInfo('GMS UI report data: %s, GMS Database data: %s.' % (self.ui_rep, self.gms_db))
        assert_true(assertRecordsEqual(self.ui_rep, self.gms_db))
        
        #Reboot appliance A.
        self.tree.disselect(self.tree.el['link tree_root'])
        self.spsession = ApplianceSession(self.app1)
        self.step.genStep('Reboot appliance "%s (%s)".' % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        self.report.waitProgressBarInvisiable()
        self.menu.open(self.menu.el['link administration'], self.menu.el['link mtn_reboot_shutdown'])
        rs = RebootShutdown()
        rs.be.radiobutton(ui_name=rs.el['radiobutton def_reboot'], section=rs.el['section reboot_shutdown_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section reboot_shutdown_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section confirm_dialog']).click(2)
        self.tree.select(self.tree.el['link tree_root'])
        self.report.waitProgressBarInvisiable()
        
        #Click on "Refresh" button and verify 'Operational State' column changes.
        self.step.genStep('Click on "Refresh" button and verify "Operational State" column changes.')
        orig_stat = [x for x in self.ui_rep if self.app1['name'].upper() in x][0][3]
        for i in range(30):
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitProgressBarInvisiable()
            new_ui_rep = self.report.tb.data(columns="", included=False)
            new_stat = [x for x in new_ui_rep if self.app1['name'].upper() in x][0][3]
            self.step.genInfo('Orig stat: %s, New stat: %s.' % (orig_stat, new_stat))
            if orig_stat != new_stat:
                break
            time.sleep(10)
        assert_true(i != 29)
        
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
