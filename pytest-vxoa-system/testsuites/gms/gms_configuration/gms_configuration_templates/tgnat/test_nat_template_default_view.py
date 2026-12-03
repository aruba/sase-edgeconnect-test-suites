import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.TestTgNatDefaultView,
    pytest.mark.sanity_test
]
class TestTgNatDefaultView(unittest.TestCase):
    """
    Verify the NAT template in Default Template Group 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_nat"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        self.tg.tb(index=self.els['table hdr_pri'])
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TgNatDefaultView(self):
        self.step.genStep('Switch to Default Template Group and select NAT template')
        self.tg.switchTempGroup(self.els["default_temp_group"])
        self.tg.switchTemplate(self.els["link tn_nat"])
        
        self.step.genStep('Verify all the default elements are enabled and displayed.')
        natel = self.tg.be.el["gms_templates_nat"]
        ctn_sec = self.tg.be.icon(attr=natel['icon ctn_sec']).xpath
        nat_title = self.tg.be.text(ui_name=natel['text title'], section=ctn_sec)
        help_link = self.tg.be.text(ui_name=natel['text title_help'], section=ctn_sec)
        basic_sec = self.tg.be.icon(attr=natel['icon basic_ctn']).xpath
        cbx_nai = self.tg.be.checkbox(ui_name=natel['text nai'], axes='following-sibling', section=basic_sec)
        nai_natip = self.tg.be.text(ui_name=natel['text nat_ip'], section=basic_sec)
        nai_auto = self.tg.be.text(ui_name=natel['text nat_auto'], section=basic_sec)
        cbx_nai_fb = self.tg.be.checkbox(ui_name=natel['text fallback'], axes='following-sibling', section=basic_sec)
        cbx_nao = self.tg.be.checkbox(ui_name=natel['text nao'], axes='following-sibling', section=basic_sec)
        nao_natip = self.tg.be.text(ui_name=natel['text nat_ip'], section=basic_sec, num=2)
        nao_auto = self.tg.be.text(ui_name=natel['text nat_auto'], section=basic_sec, num=2)
        nao_fb = self.tg.be.text(ui_name=natel['text fallback'], section=basic_sec, num=2)
        cbx_nao_fb = self.tg.be.checkbox(ui_name=natel['text nao'], axes='following-sibling', num=2, section=basic_sec)
        btn_adv = self.tg.be.icon(attr=natel['icon adv_btn'], section=ctn_sec)
        text_adv = self.tg.be.text(ui_name=natel['text adv_set'], section=ctn_sec)
        for elt in [nat_title, help_link, cbx_nai, nai_natip, nai_auto, cbx_nai_fb, cbx_nao, nao_natip, nao_auto, nao_fb, cbx_nao_fb, btn_adv, text_adv]:
            assert_true(elt.is_displayed() and elt.is_enabled())
        
        self.step.genStep('Verify values of all basic checkbox are False.')
        for elt in [cbx_nai, cbx_nai_fb, cbx_nao, cbx_nao_fb]:
            assert_false(elt.value)
        
        self.step.genStep('Verify advanced settings are concealed.')
        adv_sec = self.tg.be.icon(attr=natel['icon ad_content'], section=ctn_sec)
        assert_false(adv_sec.is_displayed())
        
        self.step.genStep('Click advanced button.')
        btn_adv.click()
        
        self.step.genStep('Verify text "Advanced Setings" is still showed.')
        assert_true(text_adv.is_displayed() and text_adv.is_enabled())
        
        self.step.genStep('Verify advanced settings are displayed.')
        assert_true(adv_sec.is_displayed())
        
        self.step.genStep('Verify selecter of map is showed and enabled.')
        map_btns_sec = self.tg.be.icon(attr=natel['icon map_btns']).xpath
        map_slt = self.tg.be.select(comment='Map Selector.', section=map_btns_sec)
        assert_true(map_slt.is_displayed() and map_slt.is_enabled())
        
        self.step.genStep('Verify checkbox of "active" is enabled and is set to true.')
        cbx_act = self.tg.be.checkbox(ui_name=natel['checkbox active_map'], section=map_btns_sec, axes='preceding-sibling')
        assert_true(cbx_act.is_displayed() and cbx_act.is_enabled())
        assert_true(cbx_act.value)
        
        self.step.genStep('Verify buttons status for adding map, adding rule, renaming map and deleting map are right.')
        btn_add_map = self.tg.be.button(ui_name=natel['button add_map'], section=map_btns_sec)
        btn_del_map = self.tg.be.button(ui_name=natel['button del_map'], section=map_btns_sec)
        btn_rnm_map = self.tg.be.button(ui_name=natel['button rename_map'], section=map_btns_sec)
        btn_add_rule = self.tg.be.button(ui_name=natel['button add_rule'], section=ctn_sec)
        for btn in [btn_add_map, btn_rnm_map, btn_add_rule]:
            assert_true(btn.is_enabled() and btn.is_displayed())
        assert_true(btn_del_map.is_displayed())
        
        self.step.genStep('Verify nat table is showed.')
        tb_el = self.tg.be.icon(attr=self.tg.be.el['common_element']['icon grid_container'])
        assert_true(tb_el.is_displayed() and tb_el.is_enabled())
        
        self.step.genStep('Verify table headers are correct.')
        exp_hdrs = list(self.tg.be.dict_filter(natel, ['table hdr_']).values())
        act_hdrs = [x for x in self.tg.tb.header if x]
        assert_equal(sorted(exp_hdrs), sorted(act_hdrs))
        
        self.step.genStep('Verify value of default rule is correct.')
        assert_equal([['1000', 'Protocol ip', 'no-nat', 'none', 'auto', False, '']], self.tg.tb.data('', False))
   
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
