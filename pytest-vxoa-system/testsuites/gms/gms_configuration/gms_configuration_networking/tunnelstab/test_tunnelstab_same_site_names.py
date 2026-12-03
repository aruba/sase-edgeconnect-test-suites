import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.TestTunnelstabSameSiteNames
]
class TestTunnelstabSameSiteNames(unittest.TestCase):
    """
    GMS-10503: Verify same site names could be assigned to appliances
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = TunnelsTab()
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        Menu().open(self.report.menu_nav[0],self.report.menu_nav[1])
       
    def test_tunnelstabSameSiteNames(self):
        self.step.genStep("Click on button '%s'." % self.report.el['button def_rs'])
        self.report.be.button(ui_name=self.report.el['button def_rs']).click(1)
        
        self.step.genStep("Verify dialog '%s' is displayed." % self.report.el['section site_dlg'])
        assert_true(self.report.be.text(ui_name=self.report.el['section site_dlg']).is_displayed())
        
        self.step.genStep("Assign same site names to both appliances.")
        site_name = genRandomChar('alphabet', 8)
        site_tb = self.report.tb(table=self.report.el['section site_dlg'])
        site_tb.set(row=1, value={self.report.el['table site_site']:site_name})
        site_tb.set(row=2, value={self.report.el['table site_site']:site_name})
        ui_data = site_tb.data()
        exp_data = [[ApMgmGlobals.getAppliance()['name'].upper(), site_name], [ApMgmGlobals.getOtherAppliance()['name'].upper(), site_name]]
        
        self.step.genStep("Click on button Apply to save the changes.")
        self.report.be.button(ui_name=self.report.el['button site_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog '%s' is closed." % self.report.el['section site_dlg'])
        assert_false(self.report.be.text(ui_name=self.report.el['section site_dlg']).is_existed())
        
        self.step.genStep("Verify msg '%s' is displayed." % self.report.el['text success'])
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el['text success'])
        
        self.step.genStep("Verify site names are saved via checking REST data.")
        self.rest_raw = rest_raw = getGmsRestSession(GmsRestURL.APPLIANCE)
        rest_data = []
        for r in rest_raw:
            rest_data.append([r['hostName'],r['site']])
        self.step.genInfo("Rest: %s, exp: %s." % (rest_data, exp_data))
        assert_true(assertRecordsEqual(rest_data, exp_data))
        self.step.genInfo("UI: %s, exp: %s." % (ui_data, exp_data))
        assert_true(assertRecordsEqual(ui_data, exp_data))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for r in self.rest_raw:
                postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % r['id'], {'id':r['id'], 'site':''})
            Sel().quit()
