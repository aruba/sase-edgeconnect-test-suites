import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_cancel_function
]
class TestBgpcancelfunction(unittest.TestCase):
    """
    Verify the fuction of "cancel" button
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_BgpCancelFunction(self):
        self.page = ConfBgp()
        self.step.genStep("get the status of 'enable bgp'")
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        original_status = self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).value
        assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_enabled())
        if original_status == True:
            self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(False)
            assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_displayed())
        else:
            self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
            assert_true(self.page.be.button(ui_name=self.page.el['button def_cancel']).is_displayed())
        
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(1)
        get_status = self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).value
        assert_equal(get_status,original_status)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
