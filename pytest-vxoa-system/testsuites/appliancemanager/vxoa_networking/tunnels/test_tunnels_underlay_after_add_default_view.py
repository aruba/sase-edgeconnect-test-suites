import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_after_add_default_view
]
class TestTunnelsUnderlayAfterAddDefaultView(unittest.TestCase):
    """
    Verify the default view of 'Configuration - tunnel-underlay after click add underlay' page.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels(True)

    def test_tunnels_underlay_after_add_default_view(self):
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(1)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.exp_btn_status = {self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section):True,self.page.be.button(ui_name=self.page.el['button cancel'],section=self.el_section):True}
        for key,val in self.page.be.dict_filter(self.page.el,['button u_','select u_','text u_','checkbox u_','inputbox u_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())
            if val in self.exp_btn_status and tgt_el.type == 'button':
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])
 
        assert_equal(self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).options,self.drive_data['un_mode'])
        
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][2])
        assert_true(self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).is_displayed() and self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).is_displayed() and self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).is_enabled())

        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        for a,b in self.page.be.dict_filter(self.page.el,['select i_','inputbox i_','text i_']).items():
            self.step.genInfo("Verify '%s' is displayed." % b)
            ike_el = self.page.be.auto_detect(element_type=a, ui_name=b, section=self.el_section)
            assert_true(ike_el.is_displayed())
        
        assert_true(self.page.be.inputbox(ui_name=self.page.el['text i_dead'],section=self.el_section,num=1).is_displayed())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['text i_dead'],section=self.el_section,num=2).is_displayed())
        
        self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).click(1)
        for c,d in self.page.be.dict_filter(self.page.el,['select p_','inputbox p_','text p_','checkbox p_']).items():
            self.step.genInfo("Verify '%s' is displayed." % d)
            ipsec_el = self.page.be.auto_detect(element_type=c, ui_name=d, section=self.page.el['text p_ipsec'],ignore_hidden=True)
            assert_true(ipsec_el.is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
