import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_default_view,
    pytest.mark.sanity_test
]
class TestBusinessIntentOverlaysDefaultView(unittest.TestCase):
    """
    Verify the default view of Business Intent Overlays 
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = BusinessIntentOverlaysTab()
        
    def test_businessIntentOverlaysDefaultView(self):
        self.step.genStep('Open the page Business Intent Overlays directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Verify all elements are displayed.")
        self.report.be.text(ui_name=self.report.el['text def_title'], ignore_hidden=True).is_displayed()
        
        self.step.genStep("Click the link 'Apply Overlays', verify the page will go to 'Apply Overlays'.")
        #self.report.be.link(ui_name=self.report.el['link apply_overlays'], section=self.report.el['text apply_overlays'], axes="preceding-sibling", ignore_hidden=True).click(3)
        self.report.be.text(ui_name=self.report.el['text apply_overlays'], ignore_hidden=True).is_displayed()
        
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.report.be.text(ui_name=self.report.el['text def_overly_name'], ignore_hidden=True).is_displayed()
        assert_true(self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text def_match_traffic'], ignore_hidden=True, section=self.report.el['text def_title']).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text def_topology'], ignore_hidden=True, section=self.report.el['text def_overly_name']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_mesh'], section=self.report.el['text def_topology'],axes="preceding-sibling",ignore_hidden=True).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_hub'], section=self.report.el['text def_topology'],axes="preceding-sibling",ignore_hidden=True).is_displayed())
        assert_true(self.report.be.link(ui_name=self.report.el['link def_add'], section=self.report.el['text con_to_hub']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_peer_unavailable_action'], ignore_hidden=True, section=self.report.el['text def_title']).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text def_route_mat_tra_wan'], ignore_hidden=True, section=self.report.el['text def_title']).is_displayed())
        #assert_true(self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_tra_on'], section=self.report.el['text tra_acc_poli']).is_displayed())
        #assert_true(self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_use_acl_mat_traffi'], section=self.report.el['text tra_acc_poli']).is_displayed())
        #assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox def_use_acl_traffi'], section=self.report.el['text def_or']).is_displayed())
        
        assert_true(self.report.be.text(ui_name=self.report.el['text def_primary'], ignore_hidden=True, section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_backup'], ignore_hidden=True, section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        #assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox def_cross_conn_providers'], section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_use_backup_port'], ignore_hidden=True, section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_blackout'], section=self.report.el['text def_use_backup_port']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_brownout'], section=self.report.el['text def_use_backup_port']).is_displayed())
        #assert_true(self.report.be.text(ui_name=self.report.el['text def_link_brown_thre'], ignore_hidden=True, section=self.report.el['text def_overlay_policy']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox def_loss'], section=self.report.el['text def_link_brown_thre']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox def_latency'], section=self.report.el['text def_link_brown_thre']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox def_jitter'], section=self.report.el['text def_link_brown_thre']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_high_availability'], section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_high_quality'], section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_high_throughput'], section=self.report.el['text def_route_mat_tra_wan']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_high_efficiency'], section=self.report.el['text def_route_mat_tra_wan']).is_displayed())


        assert_true(self.report.be.text(ui_name=self.report.el['text def_internet_traffic'], ignore_hidden=True, section=self.report.el['text def_title']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_preferred_policy_order'], ignore_hidden=True, section=self.report.el['text def_internet_traffic']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_policies'], ignore_hidden=True, section=self.report.el['text def_internet_traffic']).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text def_traffic_management'], ignore_hidden=True, section=self.report.el['text def_title']).is_displayed())
        assert_true(self.report.be.select(ui_name=self.report.el['select def_lan_dscp'], ignore_hidden=True, section=self.report.el['text def_traffic_management']).is_displayed())
        assert_true(self.report.be.select(ui_name=self.report.el['select def_shap_tra_class'], ignore_hidden=True, section=self.report.el['text def_traffic_management']).is_displayed())
        assert_true(self.report.be.select(ui_name=self.report.el['select def_wan_dscp'], ignore_hidden=True, section=self.report.el['text def_traffic_management']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text boost_license'], ignore_hidden=True, section=self.report.el['text def_traffic_management']).is_displayed())
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox def_boost_this_traffic'], section=self.report.el['text boost_license'], ignore_hidden=True).is_displayed())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button def_save'], ignore_hidden=True).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_save_as'], ignore_hidden=True).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_cancel'], ignore_hidden=True).is_displayed())
        
        time.sleep(10)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
