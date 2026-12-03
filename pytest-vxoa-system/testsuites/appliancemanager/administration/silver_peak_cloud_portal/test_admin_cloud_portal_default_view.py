import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.EcorgCloudPortal,
    pytest.mark.TestadmincloudportalDefview
]
class TestadmincloudportalDefview(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the Default View of page "Ecorg cloud portal" is correct.
    author: zzhou
    """
    def init(self):
        self.page = AdminCloudPortal()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
       
    def el_is_displayed(self):        
        self.step.genStep("verify the other elements is displayed")
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val,).is_displayed())
        
    def test_admincloudportalDefview(self):
        self.vxoaDefaultViewTemp()
        
    

