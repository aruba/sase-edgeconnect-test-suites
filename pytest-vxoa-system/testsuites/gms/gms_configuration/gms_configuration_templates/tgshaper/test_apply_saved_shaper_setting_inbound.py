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
    pytest.mark.TestTGApplySavedShaperSettingInbd
]
class TestTGApplySavedShaperSettingInbd(unittest.TestCase):
    """
    Verify function of applying saved template group settings to appliances--Inbound Shaper.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tg.tb = Table('')
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TGApplySavedShaperSettingInbd(self):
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
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        
        self.step.genStep("Switch to inbound and add a new shaper.")
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        
        self.step.genStep("Change one traffic values of inbound shaper wan and enable it.")
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        pri_in = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        tf_num_in = random.choice(pri_in)
        pri_in.remove(tf_num_in)
        self.tg.tb.set(row=tf_num_in+1, value=entry)
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_inbd, axes='preceding-sibling')
        ckb_en_shp.set(True)
        if tf_num_in == 9:
            tf_num_in = 1
        elif tf_num_in != 0:
            tf_num_in = tf_num_in + 1
        in_wan = sorted(self.tg.tb.data())[tf_num_in]
        
        self.step.genStep("Add new shaper for inbound and change one traffic values of it.")
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)
        crt_shaper_sec = self.tg.be.icon(attr=el['icon dialog_crt_shp']).xpath
        ipb_sn = self.tg.be.inputbox(ui_name=el['inputbox shaper_name'], section=crt_shaper_sec)
        ipb_sn.set(el['text interface_name0'])
        ipb_sn.loc.send_keys('\ue004')
        self.tg.be.button(ui_name=el['button add'], section=el['text add_shaper']).click(0.5)
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        tf_num_in0 = random.choice(pri_in)
        self.tg.tb.set(row=tf_num_in0+1, value=entry)
        if tf_num_in0 == 9:
            tf_num_in0 = 1
        elif tf_num_in0 != 0:
            tf_num_in0 = tf_num_in0 + 1
        in_wan0 = sorted(self.tg.tb.data())[tf_num_in0]
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        assert_equal(self.tg.be.el['gms_templates_shaper']['text apply_msg'], apply_msg[app['name'].upper()][self.temp])
        
        self.step.genStep('Verify table data for first inbound shaper is right in appliance A.')
        rd_in = getShaperByRestURL(direction='inbound')
        all_data = sorted(rd_in[el['text interface_default']]['traffic-class'])[tf_num_in]
        all_data.pop(7)
        all_data.pop(4)
        assert_equal(all_data, in_wan)
        
        self.step.genStep('Verify the first inbound shaper is enabled in appliance A.')
        assert_equal(True, rd_in[el['text interface_default']]['enable'])
        
        self.step.genStep('Verify table data for second inbound shaper is right in appliance A.')
        
        all_data = sorted(rd_in[el['text interface_name0']]['traffic-class'])[tf_num_in0]
        all_data.pop(7)
        all_data.pop(4)
        assert_equal(all_data, in_wan0)
        
        self.step.genStep('Verify the second inbound shaper is disabled in appliance A.')
        assert_equal(False, rd_in[el['text interface_name0']]['enable'])
        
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
