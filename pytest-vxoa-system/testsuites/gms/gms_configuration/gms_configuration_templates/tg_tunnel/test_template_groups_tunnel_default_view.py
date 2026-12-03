import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_tunnel,
    pytest.mark.test_template_groups_tunnel_default_view,
    pytest.mark.sanity_test
]
class TestTemplategroupTunnelDefaultView(unittest.TestCase):
    """
    sel-1104: Verify status and value of default web elements are right.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_templategroupTunnelDefaultView(self):
        el = self.tg.be.el['gms_templates_tunnels']
        temp = self.tg.el["link tn_tunnel"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        tgels = self.tg.be.el['gms_templates']
        tun_sec = self.tg.be.icon(attr=tgels['icon temp_cont']).xpath

        self.step.genStep('Verify all default elements are displayed')
        for key,val in list(self.tg.be.dict_filter(el, ['inputbox', 'checkbox','text title','radiobutton','select admin_state','select mode','select ipsec_anti_replay_win','select fec_ratio','select fec','select dscp','select fast_enabled']).items()):
            auto_test = self.tg.be.auto_detect(element_type=key, ui_name=val, section=tun_sec)
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(auto_test.is_displayed() and auto_test.is_enabled()) 
        
        self.step.genStep('Verify select element Authentication Algorithm is displayed and not enabled.')
        slt_auth_alg = self.tg.be.select(ui_name=el['select auth_alg'], section=tun_sec)
        assert_true(slt_auth_alg.is_displayed() and (not slt_auth_alg.is_enabled()))
        
        self.step.genStep('Verify select element Encryption Algorithm is displayed and not enabled.')
        slt_ency = self.tg.be.select(ui_name=el['select encry_alg'], section=tun_sec)
        assert_true(slt_ency.is_displayed() and (not slt_ency.is_enabled()))
    
        self.step.genStep('Verfy help icon is displayed and enabled.')
        help_link = self.tg.be.icon(attr=el['icon help_link'], ignore_hidden=True,section=tun_sec)
        assert_true(help_link.is_enabled() and help_link.is_displayed())
        
        self.step.genStep('Click help icon, Verify the help content is displayed.')
        help_link.click(1)
        help_cnt = self.tg.be.icon(attr=el['icon help_cnt'], attr_partial=True,section=tun_sec)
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
