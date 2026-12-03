import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_templateShaperDefView,
    pytest.mark.sanity_test
]
class TestTemplateShaperDefView(unittest.TestCase):
    """
    sel-885: Verify status and value of default web elements are right.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_templateShaperDefView(self):
        temp = self.tg.el["link tn_shaper"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        el = self.tg.be.el['gms_templates_shaper']
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        
        self.step.genStep('Verify title "%s" is displayed and enabled.' % el['text sub_title'])
        shp_sec = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon temp_cont']).xpath
        big_title = self.tg.be.text(ui_name=el['text sub_title'], section=shp_sec)
        assert_true(big_title.is_enabled() and big_title.is_displayed())
        
        self.step.genStep('Verfy help icon is displayed and enabled.')
        help_link = self.tg.be.icon(attr=el['icon help_link'], section=shp_sec)
        assert_true(help_link.is_enabled() and help_link.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_inbound'])
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        assert_true(btn_inbd.is_enabled() and btn_inbd.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_outbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        assert_true(btn_outbd.is_enabled() and btn_outbd.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and disabled.' % el['button def_del_shaper'])
        btn_del_shp = self.tg.be.button(ui_name=el['button def_del_shaper'], section=sec_outbd)
        assert_true(btn_del_shp.is_displayed() and (not btn_del_shp.is_enabled()))
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % el['button def_add_shaper'])
        add_shp = self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        assert_true(add_shp.is_enabled() and add_shp.is_displayed())
        
        self.step.genStep('Verify select element shaper is displayed and enabled.')
        slt_shp = self.tg.be.select(ui_name=el['select shaper_name'], section=sec_outbd)
        assert_true(slt_shp.is_enabled() and slt_shp.is_displayed())
        
        self.step.genStep('Verify checkbox "Enable shaper" is displayed and disabled.')
        ckb_en_shp = self.tg.be.checkbox(ui_name=el['checkbox enable_shaper'], section=sec_outbd, axes='preceding-sibling')
        assert_true((not ckb_en_shp.is_enabled()) and ckb_en_shp.is_displayed())
        
        self.step.genStep('Verify label is updated with the currently selected interface.')
        sec_shp1 = self.tg.be.icon(attr=el['icon margin_ctn'], attr_partial=False, section=sec_outbd).xpath
        assert_true(self.tg.be.text(ui_name=slt_shp.value, section=sec_shp1).is_displayed())
        
        self.step.genStep('Verify text "%s" is displayed.' % el['text tc'])
        assert_true(self.tg.be.text(ui_name=el['text tc'], section=sec_shp1).is_displayed())
        
        self.step.genStep('Verify all table headers are right.')
        exp_hdr = sorted(self.tg.be.dict_filter(el, 'table ').values())
        assert_equal(sorted(self.tg.tb.header), exp_hdr)
        
        self.step.genStep('Ten rows are displayed in the table.')
        assert_equal(len(self.tg.tb.data()), 10)
        not_editable_cols = [el['table id']]
        self.step.genStep('Verify data in columns %s is not editable.' % not_editable_cols)
        for i in range(10):
            for hdr in self.tg.tb.header:
                assert_equal(self.tg.tb.select(row=i+1, column=hdr)['editable'], hdr not in not_editable_cols)
        
        self.step.genStep('Click help icon, Verify the help content is displayed.')
        help_link.click()
        help_cnt = self.tg.be.icon(attr=el['icon help_cnt'], attr_partial=True, section=shp_sec)
        assert_true(help_cnt.is_displayed())
        
        self.step.genStep('Click help icon again, Verify the help content is concealed.')
        help_link.click()
        assert_false(help_cnt.is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
