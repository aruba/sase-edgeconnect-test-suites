import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_monitor,
    pytest.mark.userrole
]
class TestRoutesTabMonitor(unittest.TestCase):
    """
    sel-1320:Verify monitor user can not modify the page but but manager user can.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.report = RoutesTab()
        self.monusr = self.report.be.el['initialization']['text mon_user']
        self.mgmtusr = self.report.be.el['initialization']['text mgmt_user']
        self.step.genStep("Login as Monitor user.")
        assert_true(Login().login(self.monusr, self.monusr))
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.sp = ApMgmGlobals.getAppliance()
        self.tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        self.rest = applianceGet(self.report.rest)
        self.mif = random.choice(self.rest['lanIfs'])
        self.lif = random.choice(self.rest['wan'])
        
    def test_RoutesTabMonitor(self):
        self.step.genStep("Get original table.")
        orig_mgmt = self.report.tb_mgmt.data(columns='',included=False)
        orig_lan = self.report.tb_lan.data(columns='',included=False)
        
        self.step.genStep("Add an Mgmt route.")
        self.mgmt_subnet = "%s/32" % genIpAddr()[0]
        self.mgmt_nh = self.mif['ipaddr']
        self.mgmt_if = self.mif['ifname']
        self.mgmt_src = genIpAddr()[0]
        self.mgmt_metric = str(random.randint(1,250))
        self.mgmt_val = [self.mgmt_subnet, self.mgmt_nh, self.mgmt_if, self.mgmt_src, self.mgmt_metric]
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text mgmt']).click()
        self.report.tb_mgmt.set(value=self.mgmt_val)
        
        self.step.genStep("Add a LAN route.")
        self.lan_subnet = "%s/32" % genIpAddr()[0]
        self.lan_nh = self.lif['nexthop']
        self.lan_if = self.lif['ifname']
        self.lan_metric = str(random.randint(1,255))
        self.lan_val = [self.lan_subnet, self.lan_nh, self.lan_if, self.lan_metric]
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
        self.report.tb_lan.set(value=self.lan_val)
        
        self.step.genStep("Click on Apply button.")
        self.report.be.button(ui_name=self.report.el['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify error '%s' is displayed." % self.report.be.el['common_element']['text no_permission'])
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.be.el['common_element']['text no_permission'])
        
        self.step.genStep("Verify changes are not applied via checking REST data.")
        rest = self.report.parseRest(applianceGet(self.report.rest))
        self.step.genInfo("Mgmt Rest:%s, table:%s." % (rest[self.report.el['text mgmt']], orig_mgmt))
        assert_true(assertRecordsEqual(rest[self.report.el['text mgmt']], orig_mgmt))
        self.step.genInfo("LAN Rest:%s, table:%s." % (rest[self.report.el['text lan']], orig_lan))
        assert_true(assertRecordsEqual(rest[self.report.el['text lan']], orig_lan))
        
        self.step.genStep("Re-login as Mgmt user.")
        Logout().logout()
        assert_true(Login().login(self.mgmtusr, self.mgmtusr))
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Re-add Mgmt and LAN routes.")
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text mgmt']).click()
        self.report.tb_mgmt.set(value=self.mgmt_val)
        self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan']).click()
        self.report.tb_lan.set(value=self.lan_val)
        
        self.step.genStep("Click on Apply button.")
        self.report.be.button(ui_name=self.report.el['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify success msg '%s' is displayed." % self.report.el['text apply_success'])
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el['text apply_success'])
        
        self.step.genStep("Verify changes are saved via checking REST data.")
        rest = self.report.parseRest(applianceGet(self.report.rest))
        self.step.genInfo("Mgmt Rest:%s, table:%s." % (rest[self.report.el['text mgmt']], orig_mgmt+[self.mgmt_val]))
        assert_true(assertRecordsEqual(rest[self.report.el['text mgmt']], orig_mgmt+[self.mgmt_val]))
        self.step.genInfo("LAN Rest:%s, table:%s." % (rest[self.report.el['text lan']], orig_lan+[self.lan_val]))
        assert_true(assertRecordsEqual(rest[self.report.el['text lan']], orig_lan+[self.lan_val]))
        
    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            self.report.tb_mgmt.delete()
            self.report.tb_lan.delete()
            self.report.be.button(ui_name=self.report.el['button def_apply']).click()
            self.report.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
