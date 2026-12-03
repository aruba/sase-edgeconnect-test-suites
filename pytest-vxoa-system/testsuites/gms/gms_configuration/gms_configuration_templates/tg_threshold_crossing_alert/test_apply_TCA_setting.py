import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_threshold_crossing_alert,
    pytest.mark.TestTGApplyTCASetting,
    pytest.mark.sanity_test
]
class TestTGApplyTCASetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--'Threshold Crossing Alert'.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TGApplyTCASetting(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Select one appliance")
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        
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
        assert_equal(self.tg.be.el["gms_templates_tca"]["text apply_msg"], apply_msg[app['name'].upper()][self.tg.el['link tn_tca']])
        
        self.step.genStep("Verify new settings by rest api")
        app1_rest = applianceGet(RestURL.TCA_SYSTEM)
        assert_equal(app1_rest['utilization']['dft']['rising']['clearVal'], rising_clear)
        assert_equal(app1_rest['utilization']['dft']['falling']['clearVal'], falling_clear)
        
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
