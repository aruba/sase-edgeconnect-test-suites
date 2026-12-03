import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_tunnel,
    pytest.mark.test_template_groups_tunnel_apply_default_setting
]
class TestTemplateGroupsTunnelDefalutSetting(unittest.TestCase):
    """
    Verify function of applying template group settings with 'Make these the Defaults for New Tunnels' to appliances--Tunnel.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_users"]
        self.tunnel_el = self.tg.be.el["gms_templates_tunnels"]
        
    def test_TemplateGroupsTunnelDefalutSetting(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        time.sleep(2)
        
        self.temp = self.tg_el["link tn_tunnel"]
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Get the original value of existed tunnel.")
        rest_dict_original = applianceGet(RestURL.TUNNELS, 'other_app')
        self.original_value = self.tg.parseTunnelRest(rest_dict_original)
        self.step.genInfo("Original value of existed tunnel is: %s" % self.original_value)
        if len(list(self.original_value.keys())) != 1:
            self.step.genWarning("The number of tunnels are more than 1, skip the test.")
            assert_true(False)
        
        self.step.genStep("Change Settings")
        ran_list = self.tg.be.select(ui_name=self.tunnel_el['select admin_state'], axes="following-sibling", ignore_hidden=True).options
        admin_state_ui = random.choice(ran_list)
        self.tg.be.select(ui_name=self.tunnel_el['select admin_state'], axes="following-sibling", ignore_hidden=True).set(admin_state_ui)
        self.tg.be.inputbox(ui_name=self.tunnel_el['inputbox udp_flows'], axes="following-sibling", ignore_hidden=True).set(random.randint(0,500))
        
        self.step.genStep("Select the other appliance of testbed.")
        other_app = ApMgmGlobals.getOtherAppliance()
        self.test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTree().select(self.test_app)

        self.step.genStep("Apply the template %s" % self.temp)
        self.success_status = "%s" % (self.drive_data["success_prompt"][0])
        assert_equal(self.success_status, self.tg.applyTemp(self.temp)[other_app['name'].upper()][self.temp])
        
        self.step.genStep("Get data that user defined by REST URL")
        rest_data = applianceGet(RestURL.TUNNELS, 'other_app')
        self.step.genInfo("rest_data======%s" % rest_data)
        admin_state_ui = self.tg.be.select(ui_name=self.tunnel_el['select admin_state'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(admin_state_ui,rest_data['default']['admin'])
        
        mode_ui = self.tg.be.select(ui_name=self.tunnel_el['select mode'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(mode_ui,rest_data['default']['mode'])
        
        udp_dest_port_ui = self.tg.be.inputbox(ui_name=self.tunnel_el['inputbox udp_dest_port'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(int(udp_dest_port_ui),int(rest_data['default']['udp_dest_port']))
        
        udp_flows_ui = self.tg.be.inputbox(ui_name=self.tunnel_el['inputbox udp_flows'], axes="following-sibling", ignore_hidden=True).value
        assert_equal(int(udp_flows_ui),int(rest_data['default']['udp_flows']))
            
    def tearDown(self):
        try:
            DynaTree().select(self.tg.be.el['gms_tree']['link tree_root'])
            self.step.genStep("Apply the template %s" % self.temp)
            self.tg.delTempGroup()
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
