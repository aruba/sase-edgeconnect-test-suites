import pytest
from api.common.gms_dependency import *
from api.common.table import Table

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.TestTGApplySavedWithDefGrp
]
class TestTGApplySavedWithDefGrp(unittest.TestCase):
    """
    sel-904: Verify scenario applying default template group with Inbound and Outbound.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TGApplySavedWithDefGrp(self):
        self.el = el = self.tg.be.el['gms_templates_shaper']
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Select one appliance")
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        self.sec_inbd = sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        
        self.step.genStep('Get the original setting for outbound mode.')
        out_wan = self.tg.tb.data()
        
        self.step.genStep("Switch to inbound and add a new shaper.")
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        
        self.step.genStep("Get the original setting for inbound mode.")
        in_wan = self.tg.tb.data()
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[app['name'].upper()][self.temp])
        
        rd_in = getShaperByRestURL(direction='inbound')
        rd_out = getShaperByRestURL()
        
        self.step.genStep('Verify table data for outbound shaper is right in appliance A')
        for rd in rd_out[el['text interface_default']]['traffic-class']:
            rd.pop(7)
            rd.pop(4)
        assert_true(assertRecordsEqual(rd_out[el['text interface_default']]['traffic-class'], out_wan))
        
        self.step.genStep('Verify table data for inbound shaper is right in appliance A.')
        for rd in rd_in[el['text interface_default']]['traffic-class']:
            rd.pop(7)
            rd.pop(4)  
        assert_true(assertRecordsEqual(rd_in[el['text interface_default']]['traffic-class'], in_wan))
        
        self.step.genStep('Verify the first inbound shaper is disabled in appliance A.')
        assert_equal(False, rd_in[el['text interface_default']]['enable'])
        
    def tearDown(self):
        try:
            self.step.genStep("Delete new inbound shaper and restore appliance setting.")
            self.tg.be.button(ui_name=self.el['button def_del_shaper'], section=self.sec_inbd).click(0.5)
            self.tg.be.button(ui_name=self.el['button del'], section=self.el['text delete_shaper']).click(0.5)
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
