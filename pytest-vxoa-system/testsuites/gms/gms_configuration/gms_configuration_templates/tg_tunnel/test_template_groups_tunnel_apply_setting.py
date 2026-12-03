import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_tunnel,
    pytest.mark.test_template_groups_tunnel_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsTunnelApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--Tunnel.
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
        self.el = self.tg.be.el["gms_templates_tunnels"]
        
    def __configureTunnelTemp(self, data):
        self.tg.be.select(ui_name=self.el['select admin_state'], axes="following-sibling", ignore_hidden=True).set(data[0])
        self.tg.be.select(ui_name=self.el['select mode'], axes="following-sibling", ignore_hidden=True).set(data[1])
        self.tg.be.checkbox(ui_name=self.el['checkbox auto_max_bw'], axes="following-sibling", ignore_hidden=True).set(data[2])
        self.tg.be.checkbox(ui_name=self.el['checkbox coal_enabled'], axes="following-sibling", ignore_hidden=True).set(data[3])
        self.tg.be.inputbox(ui_name=self.el['inputbox reorder_wait'], axes="following-sibling", ignore_hidden=True).set(data[4])
        self.tg.be.select(ui_name=self.el['select fec'], axes="following-sibling", ignore_hidden=True).set(data[5])
        self.tg.be.checkbox(ui_name=self.el['checkbox auto_mtu'], axes="following-sibling", ignore_hidden=True).set(data[6])
        self.tg.be.inputbox(ui_name=self.el['inputbox retry_count'], axes="following-sibling", ignore_hidden=True).set(data[7])
        self.tg.be.select(ui_name=self.el['select dscp'], axes="following-sibling", ignore_hidden=True).set(data[8])
        self.tg.be.inputbox(ui_name=self.el['inputbox def_latency'], axes="following-sibling", ignore_hidden=True).set(data[9])
        self.tg.be.inputbox(ui_name=self.el['inputbox def_loss'], axes="following-sibling", ignore_hidden=True).set(data[10])
        self.tg.be.inputbox(ui_name=self.el['inputbox def_jitter'], axes="following-sibling", ignore_hidden=True).set(data[11])
        self.tg.be.inputbox(ui_name=self.el['inputbox def_fast_wait'], axes="following-sibling", ignore_hidden=True).set(data[12])
        self.tg.be.inputbox(ui_name=self.el['inputbox def_fast_rtt'], axes="following-sibling", ignore_hidden=True).set(data[13])
        
    def test_TemplateGroupsTunnelApplySetting(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.temp = self.tg.be.el["gms_templates"]["link tn_tunnel"]
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        rest_dict = applianceGet(RestURL.TUNNELS, 'other_app')
        self.original_value = self.tg.parseTunnelRest(rest_dict)
        if len(list(self.original_value.keys())) != 1:
            self.step.genWarning("The number of tunnels are more than 1, skip the test.")
            assert_true(False)
        self.step.genInfo("Original value is: %s" % self.original_value)
        
        self.step.genStep("Change Settings")
        expect_data = ['down','udp',False,False,random.randint(0,500),'enable',False,random.randint(1,60),'af11',
                       random.randint(0,65535),random.randint(0,10),random.randint(0,65535),random.randint(0,65535),random.randint(0,65535)]
        self.tg.be.checkbox(ui_name=self.el['checkbox default_tunnel'], ignore_hidden=True).set(False)
        self.__configureTunnelTemp(expect_data)
        self.step.genStep("Select the other appliance of testbed.")
        other_app = ApMgmGlobals.getOtherAppliance()
        self.test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTree().select(self.test_app)
        
        self.step.genStep("Apply the template %s" % self.temp)       
        self.success_status = "%s" % (self.drive_data["success_prompt"][0])
        assert_equal(self.success_status, self.tg.applyTemp(self.temp)[other_app['name'].upper()][self.temp])
        
        self.step.genStep("Get data that user defined by REST URL")
        tunnel_data = self.tg.parseTunnelRest(applianceGet(RestURL.TUNNELS, 'other_app'))
        actual_data = list(tunnel_data.values())[0]
        self.step.genInfo("The expect data is %s, the actual data is %s." % (expect_data, actual_data))
        assert_equal(expect_data, actual_data)
        
    def tearDown(self):
        try:
            DynaTree().select(self.drive_data["tree_root"][0])
            self.__configureTunnelTemp(list(self.original_value.values())[0])
            self.step.genStep("Apply the template %s" % self.temp)
            self.tg.applyTemp(self.temp)
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
