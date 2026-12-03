import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_refresh
]
class TestRoutesTabRefresh(unittest.TestCase):
    """
    sel-1342:Verify the function of button "Refresh" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.tabnav = TabNav()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
        self.tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        self.rest = applianceGet(self.report.rest)
        self.mif = random.choice(self.rest['lanIfs'])
        self.lif = random.choice(self.rest['wan'])
    
    def test_RoutesTabRefresh(self):
        self.step.genStep("Get original table.")
        orig_mgmt = self.report.tb_mgmt.data(columns='',included=False)
        orig_lan = self.report.tb_lan.data(columns='',included=False)
        
        self.step.genStep("Add an Mgmt route via CLI.")
        self.mgmt_subnet = "%s/32" % genIpAddr()[0]
        self.mgmt_nh = self.mif['ipaddr']
        self.mgmt_if = self.mif['ifname']
        self.mgmt_src = "0.0.0.0"
        self.mgmt_metric = str(random.randint(1,250))
        self.mgmt_val = [self.mgmt_subnet, self.mgmt_nh, self.mgmt_if, self.mgmt_src, self.mgmt_metric]
        self.spsession.execute("ip route %s /32 %s %s %s" % (re.findall(r'(.*)/', self.mgmt_subnet)[0], self.mgmt_nh, self.mgmt_if, self.mgmt_metric))
        
        self.step.genStep("Add a LAN route via CLI.")
        self.lan_subnet = "%s/32" % genIpAddr()[0]
        self.lan_nh = self.lif['nexthop']
        self.lan_if = self.lif['ifname']
        self.lan_metric = str(random.randint(1,255))
        self.lan_val = [self.lan_subnet, self.lan_nh, self.lan_if, self.lan_metric]
        self.spsession.execute("ip datapath route %s /32 %s metric %s if %s" % (re.findall(r'(.*)/', self.lan_subnet)[0], self.lan_nh, self.lan_metric, self.lan_if))
        
        self.step.genStep("Wait 2 minutes and verify the refresh message.")
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        self.step.genStep("Click on button Refresh and verify the message.")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitWaitingDialogInvisiable()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        self.step.genStep("Verify the newly added routes are displayed.")
        act_mgmt = self.report.tb_mgmt.data(columns='',included=False)
        exp_mgmt = orig_mgmt + [self.mgmt_val]
        self.step.genInfo("Mgmt routes: act: %s, exp: %s." % (act_mgmt, exp_mgmt))
        assert_true(assertRecordsEqual(act_mgmt, exp_mgmt))
        act_lan = self.report.tb_lan.data(columns='',included=False)
        exp_lan = orig_lan + [self.lan_val]
        self.step.genInfo("LAN routes: act: %s, exp: %s." % (act_lan, exp_lan))
        assert_true(assertRecordsEqual(act_lan, exp_lan))
        
        self.step.genStep("Reboot appliance.")
        self.spsession.execute("write memory")
        self.spsession.execute("reboot")
        
        self.step.genStep("Click on button Refresh and verify error '%s' is displayed." % self.report.el['text unable_to_get'])
        for i in range(10):
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitWaitingDialogInvisiable()
            msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
            if msg_bar.is_displayed():
                act_error = msg_bar.text
                exp_error = self.report.el['text unable_to_get']
                if act_error == exp_error: break
            time.sleep(10)
        if i == 9: assert_true(False, "Message '%s' is not displayed." % self.report.el['text unable_to_get'])
        
        self.step.genStep("Wait until the appliance gets up.")
        assert_true(session.waitForAppliancesToReboot([self.spsession]))
        time.sleep(90)
        
        self.step.genStep("Reopen the tab.")
        self.tabnav.closeTab(self.report.menu_nav[1])
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.step.genStep("Verify no error msg is displayed.")
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        assert_false(msg_bar.is_displayed(), "Error '%s'" % msg_bar.text)
        
    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            session.waitForAppliancesToReboot([self.spsession], 10)
            self.spsession.close()
            self.spsession = ApplianceSession(self.sp)
            self.spsession.execute("no ip route %s /32 %s %s" % (re.findall(r'(.*)/', self.mgmt_subnet)[0], self.mgmt_nh, self.mgmt_metric))
            self.spsession.execute("no ip datapath route %s /32 %s" % (re.findall(r'(.*)/', self.lan_subnet)[0], self.lan_nh))
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
