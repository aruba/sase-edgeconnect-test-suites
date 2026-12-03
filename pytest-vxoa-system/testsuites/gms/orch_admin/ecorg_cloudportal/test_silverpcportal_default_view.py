import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.silverpcportal,
    pytest.mark.test_silverpcportal_default_view,
    pytest.mark.sanity_test
]
class TestsilverpcportalDefaultView(unittest.TestCase):
    """
    Verify all options displayed in the 'Ecorg cloud portal'
    author: zzhou
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.sp = SilverpcPortal()
        self.menu.open(self.sp.menu_nav[0],self.sp.menu_nav[1])

    def test_silverpcportalDefaultView(self):
        self.step.genStep("check the title name")
        title_name = self.sp.be.icon(attr=self.sp.el['icon title'],attr_partial=False,comment='Title',ignore_hidden=True).text
        self.step.genInfo(title_name)
        assert_equal(title_name,self.sp.el['text title'])
        
        self.step.genStep("check the hostanme and port number ,account name ,account key is existed and enabled")
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())
        
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox account_name'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox account_key'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
    
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox account_name'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())
        assert_true(self.sp.be.inputbox(ui_name=self.sp.el['inputbox account_key'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())
        
        assert_true(self.sp.be.text(ui_name=self.sp.el['text contact'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        assert_true(self.sp.be.text(ui_name=self.sp.el['text register'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
                
        self.step.genStep("check the button status")
        assert_true(self.sp.be.button(ui_name=self.sp.el['button def_save'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        assert_false(self.sp.be.button(ui_name=self.sp.el['button def_save'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())

        assert_true(self.sp.be.button(ui_name=self.sp.el['button def_close'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_displayed())
        assert_true(self.sp.be.button(ui_name=self.sp.el['button def_close'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).is_enabled())
        
        self.sp.be.button(ui_name=self.sp.el['button def_close'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).click(1)
       
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
