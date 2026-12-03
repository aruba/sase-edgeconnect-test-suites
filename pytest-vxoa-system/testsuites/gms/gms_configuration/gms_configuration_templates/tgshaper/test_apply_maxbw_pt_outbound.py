import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
from api.common.table import Table
import random
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.TestTGApplyPtMaxbwOutbound,
    pytest.mark.skip()
]
class TestTGApplyPtMaxbwOutbound(unittest.TestCase):
    """
    sel-903: verify scenario only change and apply max Pass-through and Max B/W for outbound.
    Because of UI change, there is no input box of passthrough max bandwidth, so disable this case.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TGApplyPtMaxbwOutbound(self):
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
        
        self.step.genStep("Change max bandwidth to half.")
        max_bd = self.tg.be.inputbox(ui_name=el['inputbox def_max_bw'], section=sec_outbd)
        max_bd_val = int(max_bd.value)/2
        max_bd.set(max_bd_val)
        
        self.step.genStep("Change max bandwidth of pass-through to half.")
        pt_max = self.tg.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')
        pt_max_val = int(pt_max.value)/2
        pt_max.set(pt_max_val)
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        
        self.step.genStep("Verify max bandwidth of first outbound shaper is updated in appliance A.")
        rd_out = getShaperByRestURL()
        assert_equal(rd_out[el['text interface_default']]['max_bw'], max_bd_val)
        
        self.step.genStep('Verify value of "Max Bandwidth" for "Pass-through Shaped Traffic" is updated in appliance A.')
        assert_equal(getPassThroughMaxBWByRestURL(), pt_max_val)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            time.sleep(10)
            self.tg.deselectAllTemplates()
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
