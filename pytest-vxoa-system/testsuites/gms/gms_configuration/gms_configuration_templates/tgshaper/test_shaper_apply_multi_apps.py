import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_tg_shaper_apply_multi_apps
]
class TestTGShaperApplyMultiApps(unittest.TestCase):
    """
    Verify function of applying saved shaper template to multi appliances.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TGShaperApplyMultiApps(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_templates_shaper']
        
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        applist = tree.getAppIPName()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep("Change first traffic values of default outbund shaper table.")
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        tn = genRandomChar("alphabet",6)
        entry = [None,tn,str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        self.tg.tb.set(row=1, value=entry)
        table_out = sorted(self.tg.tb.data())[0]
        
        self.step.genStep("Switch to inbound and add a new shaper.")
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        
        self.step.genStep("Change first traffic values of the inbound shaper table.")
        entry_in = [None,tn,str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        self.tg.tb.set(row=1, value=entry_in)
        table_in = sorted(self.tg.tb.data())[0]
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        
        self.step.genStep("Verify apply is successful.")
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[applist[0][1]][self.temp])
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[applist[1][1]][self.temp])
        
        self.step.genStep("Verify shaper data is updated in appliance A.")        
        rd_out = getShaperByRestURL()
        rd_in = getShaperByRestURL(direction='inbound')
        exp_out = sorted(rd_out[el['text interface_default']]['traffic-class'])[0]
        exp_out.pop(7)
        exp_out.pop(4)
        assert_equal(exp_out, table_out)
        exp_in = sorted(rd_in[el['text interface_default']]['traffic-class'])[0]
        exp_in.pop(7)
        exp_in.pop(4)
        assert_equal(exp_in, table_in)
        
        self.step.genStep("Verify outbound shaper is enabled and inbound shaper is disabled in appliance A.")
        assert_equal(rd_out[el['text interface_default']]['enable'], True)
        assert_equal(rd_in[el['text interface_default']]['enable'], False)
        
        self.step.genStep("Verify new setting is updated in appliance B.")
        rd_out = getShaperByRestURL(other_app='yes')
        rd_in = getShaperByRestURL(other_app='yes', direction='inbound')
        exp_out = sorted(rd_out[el['text interface_default']]['traffic-class'])[0]
        exp_out.pop(7)
        exp_out.pop(4)
        assert_equal(exp_out, table_out)
        exp_in = sorted(rd_in[el['text interface_default']]['traffic-class'])[0]
        exp_in.pop(7)
        exp_in.pop(4)
        assert_equal(exp_in, table_in)
        
        self.step.genStep("Verify outbound shaper is enabled and inbound shaper is disabled in appliance B.")
        assert_equal(rd_out[el['text interface_default']]['enable'], True)
        assert_equal(rd_in[el['text interface_default']]['enable'], False)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new group and restore setting of appliance A and B.")
            self.tg.delTempGroup()
            self.tg.deselectAllTemplates()
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
