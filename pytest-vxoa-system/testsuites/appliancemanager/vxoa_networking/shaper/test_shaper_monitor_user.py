import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperMonitorUser,
    pytest.mark.monitoruser
]
class TestAppMgmtConfShaperMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Shaper page
    author:yizhang
    """
    def init(self):
        self.page = Shaper()
        self.el_section = self.page.be.icon(attr=self.page.el['icon cmn_block'], num=2).xpath
        self.basic_element = {"self.page.be.inputbox(ui_name=self.page.el['inputbox def_wan_max_bw'], section=self.el_section)":random.randint(2000,3000),
                              "self.page.be.inputbox(ui_name=self.page.el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')":random.randint(1000,2000)}
        self.table_data = {self.page.tb:{'row':str(random.randint(1,10)), 'value':{self.page.el['table hdr_tn']:genRandomChar('alphabet',8), self.page.el['table hdr_pri']:random.randint(1,10), 
                          self.page.el['table hdr_min_mb']:random.randint(1,100), self.page.el['table hdr_ew']:random.randint(1,10000), self.page.el['table hdr_max_mb']:random.randint(1,100),
                          self.page.el['table hdr_mwt']:random.randint(1,1000000)}}}
        self.apply_btn = self.page.el['button apply']
        
    def test_AppMgmtConfShaperMonitorUser(self):
        self.vxoaMonitorUserTemp()
