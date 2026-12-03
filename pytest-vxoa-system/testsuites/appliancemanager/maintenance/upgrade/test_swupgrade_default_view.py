import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_default_view
]
class TestSWUpgradeDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Software Upgrade
    author: wchen
    """
    def init(self):
        self.page = Upgrade()
        self.exp_btn_status = {self.page.el['button def_switch_partition']: True,
                                self.page.el['button def_reboot']: True,
                                self.page.el['button def_upload_image']: True,
                                self.page.el['button def_install']: False}
        self.title_section = self.page.be.icon(attr=self.page.el['icon su_container']).xpath
                              
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.page.el['button def_local_file'])
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_local_file']).loc.get_attribute('class'))
        
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['radiobutton']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val,axes='preceding-sibling', ignore_hidden=True).is_displayed())
            if val == self.page.el['radiobutton install_reboot']:
                self.step.genInfo("Verify '{}' is selected by default.".format(val))
                assert_equal(self.page.be.auto_detect(element_type=key, ui_name=val,axes='preceding-sibling', ignore_hidden=True).value, True)
        
    def test_SWUpgradeDefaultView(self):
        self.vxoaDefaultViewTemp()
    
    def after(self):
        self.step.genInfo("Verify the '%s' table is read only." % self.page.el['text def_installed_images'])
        for i in range(1,3):
            for hdr in self.page.tb.header:
                assert_false(self.page.tb.select(row=i, column=hdr)['editable'])
        
        self.step.genStep("Switch to '%s' view." % self.page.el['button def_url'])
        self.page.be.button(ui_name=self.page.el['button def_url']).click(1)
        
        self.step.genInfo("Verify the '%s' is displayed." % self.page.el['inputbox image_url'])
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox image_url']).is_displayed())
        
        self.step.genInfo("Verify the '%s' is displayed and disabled." % self.page.el['button def_install'])
        assert_true(self.page.be.button(ui_name=self.page.el['button def_install']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_install']).is_enabled())
