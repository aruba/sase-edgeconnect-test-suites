import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_shaper_update
]
class TestBusinessIntentOverlaysShaperUpdate(unittest.TestCase):
    """
    Verify data 'Shaping Traffic Class' come from Template-Shaper
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
        
    def test_businessIntentOverlaysShaperUpdate(self):
        self.gms_menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_templates_shaper']
        
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        #sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=3).xpath
        
        self.step.genStep("Add new shaper for outbound and change one traffic values of it.")
        pri_in = [5, 6, 7, 8, 9,10]
        crt_shaper_sec = self.tg.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,100)),str(random.randint(0,100)),str(random.randint(0,100))]
        self.tf_num_out0 = random.choice(pri_in)
        pri_in.remove(self.tf_num_out0)
        self.tg.tb.set(row=self.tf_num_out0, value=entry)
        
        tg_shaper_list = []
        for tr_id in self.tg.tb.data(columns = [el['table id'], el['table name']]):
            if len(tr_id[1].strip())==0:
                tg_shaper_list.append(tr_id[0])
            else:
                tg_shaper_list.append(tr_id[0]+' '+'('+tr_id[1]+')')
        
        self.tg.be.button(ui_name=self.report.tl['button save'],section=self.tg.be.icon(attr=self.report.tl['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        
        time.sleep(100)
        
        self.step.genStep('Open the page Business Intent Overlays directly.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Get the list of 'Shaping Traffic Class'.")
        overlays_shaper_list = self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True).options
        
        self.step.genStep("Verify the shaper list on 'business Intent Overlays' come from template")
        assert_equal(sorted(tg_shaper_list),sorted(overlays_shaper_list))
        
        
    def tearDown(self):
        try:
            self.gms_menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            time.sleep(3)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
