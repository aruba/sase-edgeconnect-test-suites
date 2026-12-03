import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_users,
    pytest.mark.test_template_user_default_view,
    pytest.mark.sanity_test
]
class TestTemplateUsersDefaultView(unittest.TestCase):
    """
    Verify the default view of Users templates.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_TemplateUsersDefaultView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        tg_el = tg.be.el["gms_templates"]
        el = tg.be.el["gms_templates_users"]
        tg.tb(index=el['table user_name'])
        
        self.step.genStep("Switch to '%s' template" % tg_el["link tn_users"])
        tg.switchTemplate(tg_el["link tn_users"])
        
        self.step.genStep("Verify web elements are displayed.")
        text_elements = tg.be.dict_filter(el,["text title","text en_privilege","text user_accounts"])
        temp_content = tg.be.icon(attr=tg_el["icon temp_content"],comment='Template Content').loc
        for val in list(text_elements.values()):
            self.step.genInfo("Verify text '%s' is displayed." % val)
            assert_true(tg.be.text(ui_name=val,section=temp_content).is_displayed())
        for key,val in list(tg.be.dict_filter(el,'cli_').items()):
            self.step.genInfo("Verify '%s' element is displayed." % val)
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val,axes='following-sibling',section=tg.be.icon(attr=el['icon sec_content'],comment='CLI Section').loc).is_displayed())
        
        expect_tg_header = [el['table user_name'],el['table capability'],el['table pwd'],el['table confirm_pwd'],el['table enable']]
        tb_header = tg.tb.header[0:-1]
        self.step.genStep("Verify '%s' table header is correct." % el['text user_accounts'])
        self.step.genInfo("Expect data: %s, actual data: %s." % (expect_tg_header,tb_header))
        assert_equal(expect_tg_header,tb_header)
        
        admin_user = self.drive_data["defaultuser"][0]
        monitor_user = self.drive_data["defaultuser"][1]
        self.step.genStep("Verify '%s' and '%s' user is in the '%s' table." % (admin_user,monitor_user,el['text user_accounts']))
        expect_data = [[admin_user,admin_user],[monitor_user,monitor_user]]
        tb_data = tg.tb.data(columns=[el['table user_name'],el['table capability']])
        for entry in expect_data:
            assert_true(entry in tb_data)
        
        self.step.genStep("Verify the '%s' and '%s' of both '%s' and '%s' user can not be modified." % (el['table user_name'],el['table capability'],admin_user,monitor_user))
        for user in [admin_user,monitor_user]:
            self.step.genInfo("Verify '%s' of '%s' user can not be modified." % (el['table user_name'],user))
            assert_false(tg.tb.select(row=user,column=el['table user_name'])['editable'])
            self.step.genInfo("Verify '%s' of '%s' user can not be modified." % (el['table capability'],user))
            assert_false(tg.tb.select(row=user,column=el['table capability'])['editable'])
        
        self.step.genStep("Verify the '%s' and '%s' of both '%s' and '%s' user can not be modified." % (el['table pwd'],el['table confirm_pwd'],admin_user,monitor_user))
        for user in [admin_user,monitor_user]:
            self.step.genInfo("Verify '%s' of '%s' user can be modified." % (el['table pwd'],user))
            assert_true(tg.tb.select(row=user,column=el['table pwd'])['editable'])
            self.step.genInfo("Verify '%s' of '%s' user can be modified." % (el['table confirm_pwd'],user))
            assert_true(tg.tb.select(row=user,column=el['table confirm_pwd'])['editable'])
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
