import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_lan_apply_cancel_modify_delete
]
class TestRoutesTabLANApplyCancelModifyDelete(unittest.TestCase):
    """
    sel-1341:Verify the function of "Apply","Cancel", "Modify", "Delete" for table LAN works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        sp = ApMgmGlobals.getAppliance()
        self.tree.select("%s (%s)" % (sp['mgmt_addr'], sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        self.report.tb_lan = self.report.tb(table=self.report.el['text lan'], index=self.report.el['table lan_subnet'])
        self.add_btn = self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan'])
        self.apply_btn = self.report.be.button(ui_name=self.report.el['button def_apply'])
        self.cancel_btn = self.report.be.button(ui_name=self.report.el['button def_cancel'])
        self.spsession = ApplianceSession(sp)
        setSystemMode(self.spsession, 'bridge')
        self.spsession.close()
    
    def test_RoutesTabLANApplyCancelModifyDelete(self):
        self.step.genStep("Get original table and records the row count.")
        orig_table_data = self.report.tb_lan.data(columns='',included=False)
        orig_row_count = len(orig_table_data)
        self.__verifyRowStatistic(orig_row_count)
        self.__verifyBtnStatus(False)
        
        # Add a new route and click Apply
        self.step.genStep("Click button '%s' to add a route." % self.add_btn.text)
        self.add_btn.click()
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(True)
        
        self.step.genStep("Input valid values for all fields.")
        subnet = "%s/32" % genIpAddr()[0]
        rest = applianceGet(self.report.rest)['lanIfs']
        lanIf = random.choice(rest)
        nh = lanIf['ipaddr']
        interface = lanIf['ifname']
        metric = str(random.randint(1,255))
        val1 = [subnet, nh, interface, metric]
        self.report.tb_lan.set(value=val1)
        self.step.genStep("Click on button '%s'." % self.apply_btn.text)
        self.apply_btn.click()
        self.report.waitWaitingDialogInvisiable()
        self.step.genInfo("Verify text '%s' is displayed." % self.report.el['text apply_success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text apply_success']).is_displayed())
        self.__verifyBtnStatus(False)
        
        self.step.genStep("Verify the new route is saved via checking REST data.")
        rest_data = self.report.parseRest(applianceGet(self.report.rest))[self.report.el['text lan']]
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val1]
        self.step.genInfo("Exp: %s, rest: %s, table: %s." % (exp_data, rest_data, table_data))
        assert_true(assertRecordsEqual(exp_data, rest_data))
        assert_true(assertRecordsEqual(rest_data, table_data))
        
        # Modify the new route with different settings as below and click on button Cancel.
        self.step.genStep("Modify the new route with different settings.")
        subnet_diff = "%s/32" % genIpAddr()[0]
        lanIf = random.choice(rest)
        nh_diff = lanIf['ipaddr']
        interface_diff = lanIf['ifname']
        metric_diff = str(random.randint(1,255))
        val_diff = [subnet_diff, nh_diff, interface_diff, metric_diff]
        self.report.tb_lan.set(row=subnet, value=val_diff)
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val_diff]
        self.step.genInfo("Exp: %s, table: %s." % (exp_data, table_data))
        assert_true(assertRecordsEqual(exp_data, table_data))
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(True)
        
        self.step.genStep("Click on button Cancel.")
        self.cancel_btn.click()
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(False)
        
        self.step.genStep("Verify original settings are restored.")
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val1]
        self.step.genInfo("Exp: %s, table: %s." % (exp_data, table_data))
        assert_true(assertRecordsEqual(exp_data, table_data))
        
        self.step.genStep("Re-modify the new route with above settings.")
        self.report.tb_lan.set(row=subnet, value=val_diff)
        
        self.step.genStep("Click on button Apply.")
        self.apply_btn.click()
        self.report.waitWaitingDialogInvisiable()
        self.step.genInfo("Verify text '%s' is displayed." % self.report.el['text apply_success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text apply_success']).is_displayed())
        
        self.step.genStep("Verify the route is modified successfully by checking REST data.")
        rest_data = self.report.parseRest(applianceGet(self.report.rest))[self.report.el['text lan']]
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val_diff]
        self.step.genInfo("Exp: %s, rest: %s, table: %s." % (exp_data, rest_data, table_data))
        assert_true(assertRecordsEqual(exp_data, rest_data))
        assert_true(assertRecordsEqual(rest_data, table_data))
        
        # Add a second new route and click Cancel
        self.step.genStep("Click button '%s' to add the second route." % self.add_btn.text)
        self.add_btn.click()
        self.__verifyRowStatistic(orig_row_count+2)
        self.__verifyBtnStatus(True)
        
        self.step.genStep("Click on button '%s'." % self.cancel_btn.text)
        self.cancel_btn.click()
        
        self.step.genStep("Verify the second route is gone away.")
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(False)
        
        # Re-add the second new route and click Apply
        self.step.genStep("Re-add the second route and input valid values.")
        self.add_btn.click()
        self.__verifyRowStatistic(orig_row_count+2)
        self.__verifyBtnStatus(True)
        subnet = "%s/32" % genIpAddr()[0]
        lanIf = random.choice(rest)
        nh = lanIf['ipaddr']
        interface = lanIf['ifname']
        metric = str(random.randint(1,255))
        val2 = [subnet, nh, interface, metric]
        self.report.tb_lan.set(value=val2)
        self.step.genStep("Click on button '%s'." % self.apply_btn.text)
        self.apply_btn.click()
        self.report.waitWaitingDialogInvisiable()
        self.step.genInfo("Verify text '%s' is displayed." % self.report.el['text apply_success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text apply_success']).is_displayed())
        self.__verifyBtnStatus(False)
        
        self.step.genStep("Verify the second route is saved via checking REST data.")
        rest_data = self.report.parseRest(applianceGet(self.report.rest))[self.report.el['text lan']]
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val_diff] + [val2]
        self.step.genInfo("Exp: %s, rest: %s, table: %s." % (exp_data, rest_data, table_data))
        assert_true(assertRecordsEqual(exp_data, rest_data))
        assert_true(assertRecordsEqual(rest_data, table_data))
        
        # Click 'X' to delete the second new route and click Cancel
        self.step.genStep("Click on 'X' to delete the second new route.")
        self.report.tb_lan.delete(row=subnet)
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(True)
        
        self.step.genStep("Click on button '%s'." % self.cancel_btn.text)
        self.cancel_btn.click()
        self.__verifyRowStatistic(orig_row_count+2)
        self.__verifyBtnStatus(False)
        
        # Click 'X' to delete the second new route and click Apply
        self.step.genStep("Click on 'X' to delete the second new route again.")
        self.report.tb_lan.delete(row=subnet)
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(True)
        
        self.step.genStep("Click on button '%s'." % self.apply_btn.text)
        self.apply_btn.click()
        self.report.waitWaitingDialogInvisiable()
        self.step.genInfo("Verify text '%s' is displayed." % self.report.el['text apply_success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text apply_success']).is_displayed())
        self.__verifyRowStatistic(orig_row_count+1)
        self.__verifyBtnStatus(False)
        
        self.step.genStep("Verify the second new route is delete via checking REST data.")
        rest_data = self.report.parseRest(applianceGet(self.report.rest))[self.report.el['text lan']]
        table_data = self.report.tb_lan.data(columns='',included=False)
        exp_data = orig_table_data+[val_diff]
        self.step.genInfo("Exp: %s, rest: %s, table: %s." % (exp_data, rest_data, table_data))
        assert_true(assertRecordsEqual(exp_data, rest_data))
        assert_true(assertRecordsEqual(rest_data, table_data))
    
    def __verifyBtnStatus(self, status):
        for btn in [self.apply_btn, self.cancel_btn]:
            self.step.genInfo("Verify button '%s' is enabled or not: %s." % (btn.text, status))
            assert_equal(btn.is_enabled(), status)
        
    def __verifyRowStatistic(self, exp_row_count):
        self.step.genStep("Verify current row count is %s." % exp_row_count)
        row_count_el = self.report.be.icon(attr=self.report.el['icon lan_row'])
        
        row_statistic = int(row_count_el.text) if row_count_el.is_displayed() else 0
        self.step.genInfo("Row statistic: %s." % row_statistic)
        row_table = len(self.report.tb_lan.data())
        self.step.genInfo("Table rows: %s." % row_table)
        assert_equal(row_statistic, exp_row_count)
        assert_equal(row_table, exp_row_count)
    
    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            self.report.tb_lan.delete()
            self.apply_btn.click()
            self.report.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
