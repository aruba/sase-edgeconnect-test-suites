import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgauth,
    pytest.mark.TestTGAuthDefView,
    pytest.mark.sanity_test
]
class TestTGAuthDefView(unittest.TestCase):
    """
    Verify default view of template 'Auth/RADIUS/TACACS+' is right. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.step.genStep('Open "Templates" tab.')
    
    def test_TGAuthDefView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0], tg.menu_nav[1])
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_auth_radius_tacacs"])
        tg.switchTemplate(tgels["link tn_auth_radius_tacacs"])
        ens = tg.be.el['gms_template_auth']
        tg.tb(index=ens['text radius_server_table_header_server'])
        tg.ta_tb = tg.tb(table=ens['text tacacs_server_title'], index=ens['text tacacs_server_table_header_server'])
        
        self.step.genStep('Verify page title and help icon "?" are displayed.')
        temp_content = tg.be.icon(attr=tg.be.el['gms_templates']['icon temp_content'], comment='Template Content').xpath
        els_dict = tg.be.dict_filter(ens, ['text help', 'page_title'])
        for key, val in list(els_dict.items()):
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=temp_content).is_displayed())
        
        self.step.genStep('Verify all the elements about "Authentication Order" are displayed.')
        sect_order = tg.be.icon(attr=ens['section order']).loc
        els_dict = tg.be.dict_filter(ens, ['auth_order'])
        for key, val in list(els_dict.items()):
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=sect_order).is_displayed())
        
        self.step.genStep('Verify all the elements about "Authorization Information" are displayed.')
        sect_info = tg.be.icon(attr=ens['section info']).loc
        els_dict = tg.be.dict_filter(ens, ['auth_info'])
        for key, val in list(els_dict.items()):
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=sect_info).is_displayed())
         
        self.step.genStep('Verify the options of all selectors are right.')
        order_first_sel = tg.be.select(ui_name=ens['select auth_order_first'], axes='following-sibling', section=sect_order)
        order_sec_sel = tg.be.select(ui_name=ens['select auth_order_second'], axes='following-sibling', section=sect_order)
        order_third_sel = tg.be.select(ui_name=ens['select auth_order_third'], axes='following-sibling', section=sect_order)
        map_order_sel = tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=sect_info)
        def_user_sel = tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=sect_info)
        selectors_opts = [[order_first_sel, self.drive_data['auth_order_first']], \
                            [order_sec_sel, self.drive_data['auth_order_second']], \
                            [order_third_sel, self.drive_data['auth_order_third']], \
                            [map_order_sel, self.drive_data['auth_map_order']], \
                            [def_user_sel, self.drive_data['auth_def_user']]]
        for sel_opt in selectors_opts:
            assert_equal(sel_opt[0].options, sel_opt[1])
            
        self.step.genStep('Verify default values for "Authentication Order" are right.')
        assert_equal(order_first_sel.value, self.drive_data['auth_order_first'][0])
        assert_equal(order_sec_sel.value, self.drive_data['auth_order_second'][0])
        assert_equal(order_third_sel.value, self.drive_data['auth_order_third'][0])
        
        self.step.genStep('Verify default values for "Authorization Information" are right.')
        assert_equal(map_order_sel.value, self.drive_data['auth_map_order'][0])
        assert_equal(def_user_sel.value, self.drive_data['auth_def_user'][0])
         
        self.step.genStep('Verify all the elements about radius are displayed.')
        sect_radius = tg.be.icon(attr=ens['section radius']).loc
        els_dict = tg.be.dict_filter(ens, ['radius_server'])
        for key, val in list(els_dict.items()):
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=sect_radius).is_displayed())
            
        self.step.genStep('Verify all the elements about tacacs+ are displayed.')
        sect_tacacs = tg.be.icon(attr=ens['section tacacs']).loc
        els_dict = tg.be.dict_filter(ens, ['tacacs_server'])
        for key, val in list(els_dict.items()):
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=sect_tacacs).is_displayed())
            
        self.step.genStep('Verify table of radius is empty.')
        assert_equal(tg.tb.data(), [])
        
        self.step.genStep('Verify table of tacacs is empty.')
        assert_equal(tg.ta_tb.data(), [])
        
        self.step.genStep('Verify two "Add" buttons are enabled.')
        assert_true(tg.be.button(ui_name=ens['button radius_server_add'], section=sect_radius).is_enabled())
        assert_true(tg.be.button(ui_name=ens['button tacacs_server_add'], section=sect_tacacs).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
