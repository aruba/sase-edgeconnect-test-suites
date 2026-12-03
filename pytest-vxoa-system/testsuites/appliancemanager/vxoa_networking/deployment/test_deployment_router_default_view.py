import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.deployment,
    pytest.mark.test_deployment_router_default_view
]
class TestDeploymentRouterDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of router mode
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        
    def before(self):
        spsession = ApplianceSession(ApMgmGlobals().getAppliance())
        assert_true(setSystemMode(spsession, "router"))
        spsession.close()
        assert_true(Login().login())
        self.verify_button_link_text_status_needed = True
        self.exp_link_status = {}
        self.help_link = True
        
        self.page = ConfDeployment()
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.link_section = None
        self.exp_btn_status = {self.page.el['button def_router']:True,
                               self.page.el['button def_bridge']:True,
                               self.page.el['button def_server']:True,
                               self.page.el['button def_apply'] :False,
                               self.page.el['button def_cancel']:False}
        self.target_url = {self.page.el['link widget_config_interfaces']:self.drive_data['conf_ints_url'][0],
                           self.page.el['link widget_config_routes']:self.drive_data['conf_routes_url'][0]}
        
        self.step.genStep("Verify current mode is '%s'" % self.page.el['button def_router'])
        btn_attr = self.page.be.button(ui_name=self.page.el['button def_router'], section=self.el_section).attr_class
        assert_true(self.page.be.el['common_element']['icon active_status'] in btn_attr)
        
    def el_is_displayed(self):
        router_section = self.page.be.icon(attr=self.page.el['icon router_layout']).xpath
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox total_','checkbox inbound_shaper','text lan_interfaces','text wan_interfaces','text bandwidth','text kbps']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=router_section)
            assert_true(tgt_el.is_displayed())
        wan_section = self.page.be.icon(attr=self.page.el['icon router_wan_ifs']).xpath
        for key,val in self.page.be.dict_filter(self.page.el,['text common_','text +ip_addr','text +add']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=wan_section)
            assert_true(tgt_el.is_displayed())
        
    def test_deploymentRouterDefaultView(self):
        self.vxoaDefaultViewTemp()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals().getAppliance())
            setSystemMode(spsession, "bridge")
            spsession.close()
