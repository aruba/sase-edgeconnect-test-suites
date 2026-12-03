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
    pytest.mark.TestTGApplySavedShaperSetting,
    pytest.mark.sanity_test
]
class TestTGApplySavedShaperSetting(unittest.TestCase):
    """
    Verify function of applying saved template group settings to appliances--Outbound Shaper.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        time.sleep(50)
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        time.sleep(20)
        
    def test_TGApplySavedShaperSetting(self):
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
        
        self.step.genStep("Change one traffic values of default outbound shaper.")
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        pri_in = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        tf_num_out = random.choice(pri_in)
        pri_in.remove(tf_num_out)
        self.tg.tb.set(row=tf_num_out+1, value=entry)
        if tf_num_out == 9:
            tf_num_out = 1
        elif tf_num_out != 0:
            tf_num_out = tf_num_out + 1
        out_wan = sorted(self.tg.tb.data())[tf_num_out]
        
        self.step.genStep("Add new shaper for outbound and change one traffic values of it.")
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd).click(0.5)
        crt_shaper_sec = self.tg.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        ipb_sn = self.tg.be.inputbox(ui_name=el['inputbox shaper_name'], section=crt_shaper_sec)
        ipb_sn.set(el['text interface_name0'])
        ipb_sn.loc.send_keys('\ue004')
        self.tg.be.button(ui_name=el['button add'], section=el['text add_shaper']).click(0.5)
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        tf_num_out0 = random.choice(pri_in)
        pri_in.remove(tf_num_out0)
        self.tg.tb.set(row=tf_num_out0+1, value=entry)
        if tf_num_out0 == 9:
            tf_num_out0 = 1
        elif tf_num_out0 != 0:
            tf_num_out0 = tf_num_out0 + 1
        out_wan0 = sorted(self.tg.tb.data())[tf_num_out0]
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[app['name'].upper()][self.temp])
        
        self.step.genStep("Verify table data of first outbound shaper is updated in appliance A.")
        rd_out = getShaperByRestURL()
        all_data = sorted(rd_out[el['text interface_default']]['traffic-class'])[tf_num_out]
        all_data.pop(7)
        all_data.pop(4)
        assert_equal(all_data, out_wan)

        self.step.genStep('Verify table data for second outbound shaper is right in appliance A.')
        all_data = sorted(rd_out[el['text interface_name0']]['traffic-class'])[tf_num_out0]
        all_data.pop(7)
        all_data.pop(4)
        assert_equal(all_data, out_wan0)
        
        self.step.genStep('Verify the second outbound shaper is disabled in appliance A.')
        assert_equal(False, rd_out[el['text interface_name0']]['enable'])
        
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
