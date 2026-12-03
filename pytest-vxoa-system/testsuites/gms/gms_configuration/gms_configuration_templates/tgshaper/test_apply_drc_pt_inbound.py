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
    pytest.mark.TestTGApplyDrcPtInbd,
    pytest.mark.skip()
]
class TestTGApplyDrcPtInbd(unittest.TestCase):
    """
    sel-902: verify scenario only change DRC and max bandwidth of "Pass-Through shaped traffic" without enabling Inbound Shaper and apply them to appliance.
    Because of UI change, disable this case.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TGApplyDrcPtInbd(self):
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
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_drc = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        
        self.step.genStep("Switch to inbound and add a new shaper.")
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        
        self.step.genStep("Change value of 'Inbound Bandwidth Limit' to others.")
        self.tg.be.checkbox(ui_name=el['checkbox enable_drc'], section=sec_drc).set(True)
        sys_max_bw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        ibl_val = random.randint(1,sys_max_bw)
        self.tg.be.inputbox(ui_name=el['inputbox inbound_limit'], section=sec_drc).set(ibl_val)
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[app['name'].upper()][self.temp])
        
        self.step.genStep("Verify DRC is enabled and it's limit value is right.")
        rx_tar = applianceGet(RestURL.SYSTEM)['bw']['wan0']['rx_target']
        assert_equal(rx_tar, ibl_val)
        
        self.step.genStep('Verify the first inbound shaper is disabled in appliance A.')
        rd_in = getShaperByRestURL(direction='inbound')
        assert_equal(False, rd_in[el['text interface_default']]['enable'])
        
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
