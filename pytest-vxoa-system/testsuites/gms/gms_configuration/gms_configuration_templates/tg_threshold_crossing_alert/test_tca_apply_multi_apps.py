import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_threshold_crossing_alert,
    pytest.mark.test_tg_tca_apply_multi_apps
]
class TestTGTCAApplyMultiApps(unittest.TestCase):
    """
    Verify function of applying threshold crossing alert template to multi appliances.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TGTCAApplyMultiApps(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        applist = tree.getAppIPName()
        
        self.step.genStep("Create a new template group")
        groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(groupname)
        
        template = self.tg.el['link tn_tca']
        self.step.genStep("Switch to '%s'." % template)
        self.tg.switchTemplate(template)
        
        self.step.genStep("Save new settings")
        rising_clear = random.randint(0, 99)
        falling_clear = random.randint(1, 100)
        self.tg.tb(index=self.tg.be.el["gms_templates_tca"]["table hdr_name"])
        self.tg.tb.set(row='Tunnel utilization', value={self.tg.be.el["gms_templates_tca"]["table rising_clear"]:rising_clear, self.tg.be.el["gms_templates_tca"]["table falling_clear"]:falling_clear})
        
        self.step.genStep("Apply the template %s" % template)
        apply_msg = self.tg.applyTemp(self.tg.el['link tn_tca'])
        assert_equal(self.tg.be.el["gms_templates_tca"]["text apply_msg"], apply_msg[applist[0][1]][self.tg.el['link tn_tca']])
        assert_equal(self.tg.be.el["gms_templates_tca"]["text apply_msg"], apply_msg[applist[1][1]][self.tg.el['link tn_tca']])
        
        self.step.genStep("Verify new settings by rest api")
        app1_rest = applianceGet(RestURL.TCA_SYSTEM)
        app2_rest = applianceGet(RestURL.TCA_SYSTEM, other_app='yes')
        assert_equal(app1_rest['utilization']['dft']['rising']['clearVal'], rising_clear)
        assert_equal(app2_rest['utilization']['dft']['rising']['clearVal'], rising_clear)
        assert_equal(app1_rest['utilization']['dft']['falling']['clearVal'], falling_clear)
        assert_equal(app2_rest['utilization']['dft']['falling']['clearVal'], falling_clear)
        
    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.tg.delTempGroup()
            self.tg.applyTemp(self.tg.el['link tn_tca'])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
