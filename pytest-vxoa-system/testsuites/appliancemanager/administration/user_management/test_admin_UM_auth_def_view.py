import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.auth,
    pytest.mark.TestAdminAuthDefView
]
class TestAdminAuthDefView(unittest.TestCase):
    """
    Verify default view of page 'Administration - RADIUS / TACACS+' is right. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_AdminAuthDefView(self):
        self.step.genStep('Verify page title, "Authentication Order" title, "Authorization Information" title and help icon "?" are displayed.')
        aua = AdminUMAuth()
        els_dict = aua.be.dict_filter(aua.ens, ['text help', 'page_title', 'order_title'])
        for key, val in list(els_dict.items()):
            assert_true(aua.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        assert_true(aua.be.text(ui_name=aua.ens['text def_auth_title'], section=aua.be.icon(attr=aua.ens['section info']).loc))
        
        self.step.genStep('Verify all the selects and their texts are displayed.')
        els_dict = aua.be.dict_filter(aua.ens, ['auth_info, auth_order'])
        for key, val in list(els_dict.items()):
            assert_true(aua.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=aua.be.icon(attr=aua.ens['section auth_content']).loc).is_displayed())
         
        self.step.genStep('Verify the options of all selectors are right.')
        sec_sel = aua.be.icon(attr=aua.ens['section auth_content']).loc
        selectors_opts = [[aua.ens['select def_auth_order_first'], self.drive_data['auth_order_first'], sec_sel], \
                            [aua.ens['select def_auth_order_second'], self.drive_data['auth_order_second'], sec_sel], \
                            [aua.ens['select def_auth_order_third'], self.drive_data['auth_order_third'], sec_sel], \
                            [aua.ens['select def_auth_info_map_order'], self.drive_data['auth_map_order'], sec_sel], \
                            [aua.ens['select def_auth_info_def_user'], self.drive_data['auth_def_user'], sec_sel]]
        for sel_opt in selectors_opts:
            assert_equal(aua.be.select(ui_name=sel_opt[0], axes='following-sibling', section=sel_opt[2]).options, sel_opt[1])
         
        self.step.genStep('Verify all the elements about radius are displayed.')
        els_dict = aua.be.dict_filter(aua.ens, ['radius_server'])
        for key, val in list(els_dict.items()):
            if "table " in key: continue
            assert_true(aua.be.auto_detect(element_type=key, ui_name=val, section=aua.be.icon(attr=aua.ens['section radius']).loc).is_displayed())
            
        self.step.genStep('Verify all the elements about tacacs+ are displayed.')
        els_dict = aua.be.dict_filter(aua.ens, ['tacacs_server'])
        for key, val in list(els_dict.items()):
            if "table " in key: continue
            assert_true(aua.be.auto_detect(element_type=key, ui_name=val, section=aua.be.icon(attr=aua.ens['section tacacs']).loc).is_displayed())
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are disabled.')
        assert_false(aua.be.button(ui_name=aua.ens['button apply']).is_enabled())
        assert_false(aua.be.button(ui_name=aua.ens['button cancel']).is_enabled())
        
        self.step.genStep('Verify two "Add" buttons are enabled.')
        assert_true(aua.be.button(ui_name=aua.ens['button def_radius_server_add'], section=aua.be.icon(attr=aua.ens['section radius']).loc).is_enabled())
        assert_true(aua.be.button(ui_name=aua.ens['button def_tacacs_server_add'], section=aua.be.icon(attr=aua.ens['section tacacs']).loc).is_enabled())
        
        self.step.genStep('Verify default values for "Authentication Order" are right.')
        sel_xpath = aua.be.icon(attr=aua.ens['section auth_content']).xpath
        assert_equal(aua.be.select(ui_name=aua.ens['select def_auth_order_first'], axes='following-sibling', section=sel_xpath).value, self.drive_data['auth_order_first'][0])
        assert_equal(aua.be.select(ui_name=aua.ens['select def_auth_order_second'], axes='following-sibling', section=sel_xpath).value, self.drive_data['auth_order_second'][0])
        assert_equal(aua.be.select(ui_name=aua.ens['select def_auth_order_third'], axes='following-sibling', section=sel_xpath).value, self.drive_data['auth_order_third'][0])
        
        self.step.genStep('Verify default values for "Authorization Information" are right.')
        assert_equal(aua.be.select(ui_name=aua.ens['select def_auth_info_map_order'], axes='following-sibling', section=sel_xpath).value, self.drive_data['auth_map_order'][1])
        assert_equal(aua.be.select(ui_name=aua.ens['select def_auth_info_def_user'], axes='following-sibling', section=sel_xpath).value, self.drive_data['auth_def_user'][0])
        
        self.step.genStep('Verify table of radius is empty.')
        assert_equal(aua.tb.data(), [])
        
        self.step.genStep('Verify table of tacacs is empty.')
        assert_equal(aua.ta_tb.data(), [])
        
        self.step.genStep('Click the help link "?".')
        help_sec = aua.be.icon(attr=aua.ens['section help_frame']).loc
        help_link = aua.be.text(ui_name=aua.ens['text help'], section=help_sec)
        help_link.click()
        
        self.step.genStep('Verify the help content is displayed.')
        help_content = aua.be.icon(attr=aua.ens['icon help_content'], section=help_sec)
        assert_true(help_content.is_displayed())
        
        self.step.genStep('Click the help link "?" again.')
        help_link.click(3)
        
        self.step.genStep('Verify the help content is not displayed.')
        assert_false(help_content.is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
