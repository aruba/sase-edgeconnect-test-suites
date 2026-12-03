import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.management_ip_hostname,
    pytest.mark.test_mgmtip_default_view
]
class TestMgmtipDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify default view of Adminstrator - Management IP/Hostname page.
    author: zzhou
    """
    def init(self):
        self.page = AdminMgmtip()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
             
    def el_is_displayed(self):
        self.step.genInfo("Verify the inputbox")
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox appliance_hostname']).is_displayed())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox appliance_hostname']).is_enabled())

        self.step.genInfo("Verify the name is disabled")
        assert_false(self.page.tb.select(row=1, column=self.page.el['table name'])['editable'])
        assert_false(self.page.tb.select(row=2, column=self.page.el['table name'])['editable'])

        #verify the dhcp text
        self.step.genInfo("Verify when dhcp is true, related header is not editable")
        for i in range(0,2):
            if self.page.tb.data(columns=self.page.el['table dhcp'])[i] == True:
                assert_false(self.page.tb.select(row=i+1, column=self.page.el['table hdr_ipaddr'])['editable'])
                assert_false(self.page.tb.select(row=i+1, column=self.page.el['table hdr_nextip'])['editable'])

    def test_mgmtipDefaultView(self):
        self.vxoaDefaultViewTemp()
