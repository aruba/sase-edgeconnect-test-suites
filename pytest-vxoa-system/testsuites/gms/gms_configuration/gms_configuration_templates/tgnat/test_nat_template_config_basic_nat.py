import pytest
from api.common.gms_dependency import *
from api.common.appliancerestsession import RestURL, applianceGet

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.TestTgNatConfigBasicNat
]
class TestTgNatConfigBasicNat(unittest.TestCase):
    """
    Sel-829:Verify configuration about NAT can be set correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_nat"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        self.tg.tb(index=self.els['table hdr_pri'])
        
    def test_TgNatConfigBasicNat(self):
        self.step.genStep('Open page templates and create a test group.')
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["link tn_nat"])
        
        self.step.genStep('Set all checkboxes of basic nat settings to True.')
        natel = self.tg.be.el["gms_templates_nat"]
        basic_sec = self.tg.be.icon(attr=natel['icon basic_ctn']).xpath
        cbx_nai = self.tg.be.checkbox(ui_name=natel['text nai'], axes='following-sibling', section=basic_sec)
        cbx_nai_fb = self.tg.be.checkbox(ui_name=natel['text fallback'], axes='following-sibling', section=basic_sec)
        cbx_nao = self.tg.be.checkbox(ui_name=natel['text nao'], axes='following-sibling', section=basic_sec)
        cbx_nao_fb = self.tg.be.checkbox(ui_name=natel['text nao'], axes='following-sibling', num=2, section=basic_sec)
        for elt in [cbx_nai, cbx_nai_fb, cbx_nao, cbx_nao_fb]:
            elt.set(True)
        
        self.step.genStep('Apply the change to appliance A and B.')
        DynaTree().select(self.tg.be.el['gms_tree']['link tree_root'])
        self.tg.applyTemp(self.els['link tn_nat'])
        
        self.step.genStep('Get basic nat setting from appliance and verify they are all "True".')
        nat_cfg = applianceGet(RestURL.NAT_ALL)
        assert_equal([True, True, True, True], [nat_cfg['inbound']['enable'], nat_cfg['inbound']['fallback'], nat_cfg['outbound']['enable'], nat_cfg['outbound']['fallback']])
        nat_cfg = applianceGet(RestURL.NAT_ALL, 'yes')
        assert_equal([True, True, True, True], [nat_cfg['inbound']['enable'], nat_cfg['inbound']['fallback'], nat_cfg['outbound']['enable'], nat_cfg['outbound']['fallback']])
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the test template group and apply default nat template to all appliances.')
            self.tg.switchTempGroup(self.els["default_temp_group"])
            self.tg.applyTemp(self.els['link tn_nat'])
            self.tg.delTempGroup(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
