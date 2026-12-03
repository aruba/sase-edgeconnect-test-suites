import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_apply_saved_shaper_recalc
]
class TestTGApplySavedShaperSetting(unittest.TestCase):
    """
    GMS-12285: Verify setting "Recalc on IF State Changes" can be saved and applied to appliance--Outbound Shaper.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_apply_saved_shaper_recalc(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_templates_shaper']
        
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Select one appliance")
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        
        self.step.genStep('Set option "{}" to True.'.format(el['checkbox recalc_intf_change']))
        self.tg.be.checkbox(ui_name=el['checkbox recalc_intf_change'], ignore_hidden=True).set(True)
        
        self.step.genStep("Apply the template %s to test appliance." % self.temp)
        assert_true(self.tg.applyTemp(self.temp))
        
        self.step.genStep('Verify value of option "{}" is update to true in the appliance.'.format(el['checkbox recalc_intf_change']))
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], True)
        
        self.step.genStep('Set option "{}" to False.'.format(el['checkbox recalc_intf_change']))
        self.tg.be.checkbox(ui_name=el['checkbox recalc_intf_change'], ignore_hidden=True).set(False)
        
        self.step.genStep("Apply the template %s to test appliance." % self.temp)
        assert_true(self.tg.applyTemp(self.temp))
        
        self.step.genStep('Verify value of option "{}" is update to false in the appliance.'.format(el['checkbox recalc_intf_change']))
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], False)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            time.sleep(10)
            self.tg.deselectAllTemplates()
            GmsRest.applyDefaultTemplate()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
