import pytest
from api.common.gms_dependency import *
import time
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_tunnel,
    pytest.mark.test_template_groups_tunnel_validation
]
class TestTemplateGroupsTunnelValidation(unittest.TestCase):
    """
    Verify IPSec Anti-replay window, UDP destination port and UDP flows etc. Validations -- Tunnel
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_templateGroupsTunnelValidation(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        el = self.tg.be.el['gms_templates_tunnels']
        temp = self.tg.el["link tn_tunnel"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        
        self.step.genStep("Set the tunnel mode as 'udp', and verify the status of '%s', '%s' and '%s'." % (el['select ipsec_anti_replay_win'],el['inputbox udp_dest_port'],el['inputbox udp_flows']))
        self.tg.be.select(ui_name=el['select mode'],axes="following-sibling",ignore_hidden=True).set('udp')
        assert_false(self.tg.be.select(ui_name=el['select ipsec_anti_replay_win'],axes="following-sibling",ignore_hidden=True).is_enabled())
        for item in [el['inputbox udp_dest_port'],el['inputbox udp_flows']]:
            assert_true(self.tg.be.inputbox(ui_name=item,axes="following-sibling",ignore_hidden=True).is_enabled())
        
        self.step.genStep("Set the tunnel mode as 'gre', and verify the status of '%s', '%s' and '%s'." % (el['select ipsec_anti_replay_win'],el['inputbox udp_dest_port'],el['inputbox udp_flows']))
        self.tg.be.select(ui_name=el['select mode'],axes="following-sibling",ignore_hidden=True).set('gre')
        for key,val in list(self.tg.be.dict_filter(el,['select ipsec_anti_replay_win','inputbox udp_dest_port','inputbox udp_flows']).items()):
            assert_false(self.tg.be.auto_detect(element_type=key,ui_name=val,axes="following-sibling",ignore_hidden=True).is_enabled())
        
        self.step.genStep("Set the tunnel mode as 'ipsec', and verify the status of '%s', '%s' and '%s'." % (el['select ipsec_anti_replay_win'],el['inputbox udp_dest_port'],el['inputbox udp_flows']))
        self.tg.be.select(ui_name=el['select mode'],axes="following-sibling",ignore_hidden=True).set('ipsec')
        assert_true(self.tg.be.select(ui_name=el['select ipsec_anti_replay_win'],axes="following-sibling",ignore_hidden=True).is_enabled())
        for item in [el['inputbox udp_dest_port'],el['inputbox udp_flows']]:
            assert_false(self.tg.be.inputbox(ui_name=item,axes="following-sibling",ignore_hidden=True).is_enabled())

        self.step.genStep("Enable/Disable '%s' and verify the status of '%s'." % (el['checkbox coal_enabled'],el['inputbox coal_wait']))
        self.tg.be.checkbox(ui_name=el['checkbox coal_enabled'],axes="following-sibling",ignore_hidden=True).set(True)
        assert_true(self.tg.be.inputbox(ui_name=el['inputbox coal_wait'],axes="following-sibling",ignore_hidden=True).is_enabled())
        self.tg.be.checkbox(ui_name=el['checkbox coal_enabled'],axes="following-sibling",ignore_hidden=True).set(False)
        assert_false(self.tg.be.inputbox(ui_name=el['inputbox coal_wait'],axes="following-sibling",ignore_hidden=True).is_enabled())
        
        self.step.genStep("set '%s' as enable/disable/auto and verify the status of '%s'." % (el['select fec'],el['select fec_ratio']))
        self.tg.be.select(ui_name=el['select fec'],axes="following-sibling",ignore_hidden=True).set('enable')
        assert_true(self.tg.be.select(ui_name=el['select fec_ratio'],axes="following-sibling",ignore_hidden=True).is_enabled())
        self.tg.be.select(ui_name=el['select fec'],axes="following-sibling",ignore_hidden=True).set('disable')
        assert_false(self.tg.be.select(ui_name=el['select fec_ratio'],axes="following-sibling",ignore_hidden=True).is_enabled())
        self.tg.be.select(ui_name=el['select fec'],axes="following-sibling",ignore_hidden=True).set('auto')
        assert_false(self.tg.be.select(ui_name=el['select fec_ratio'],axes="following-sibling",ignore_hidden=True).is_enabled())
        
        self.step.genStep("Enable/Disable '%s' and verify the status of '%s'." % (el['checkbox auto_mtu'],el['inputbox mtu']))
        self.tg.be.checkbox(ui_name=el['checkbox auto_mtu'],axes="following-sibling",ignore_hidden=True).set(True)
        assert_false(self.tg.be.inputbox(ui_name=el['inputbox mtu'],axes="following-sibling",ignore_hidden=True).is_enabled())
        self.tg.be.checkbox(ui_name=el['checkbox auto_mtu'],axes="following-sibling",ignore_hidden=True).set(False)
        assert_true(self.tg.be.inputbox(ui_name=el['inputbox mtu'],axes="following-sibling",ignore_hidden=True).is_enabled())
        
        item_valid_value = {el['inputbox udp_dest_port']:[1,65535],el['inputbox udp_flows']:[1,1024],el['inputbox coal_wait']:[0,50],el['inputbox reorder_wait']:[0,500],el['inputbox mtu']:[700,9000],el['inputbox retry_count']:[1,60]}
        for item in list(item_valid_value.keys()):
            self.step.genStep("Input an invalid value in '%s'." % item)
            if item in [el['inputbox udp_dest_port'],el['inputbox udp_flows']]:
                self.tg.be.select(ui_name=el['select mode'],axes="following-sibling",ignore_hidden=True).set('udp')
            elif item in [el['inputbox coal_wait']]:
                self.tg.be.checkbox(ui_name=el['checkbox coal_enabled'],axes="following-sibling",ignore_hidden=True).set(True)
            elif item in [el['inputbox mtu']]:
                self.tg.be.checkbox(ui_name=el['checkbox auto_mtu'],axes="following-sibling",ignore_hidden=True).set(False)
            neg_values = negValue("number", item_valid_value[item],True)
            for neg_val in neg_values:
                self.tg.be.inputbox(ui_name=item,axes="following-sibling",ignore_hidden=True).set(str(neg_val)+'\ue007')
                time.sleep(1)
                assert_true(self.tg.be.icon(attr='validationMessage',attr_partial=False,ui_name=item,axes="following-sibling",ignore_hidden=True).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
