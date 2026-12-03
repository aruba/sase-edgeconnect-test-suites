import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_authentication_report_refresh
]
class TestAuthenticationReportRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" and "Refresh from appliance" buttons.
    author: yizhang
    """
    def init(self):
        self.report = AuthTab()
    
    def config(self):
        ens = self.tg.be.el['gms_template_auth']
        self.tg.setAuthOrderRandomly()
        self.tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=self.tg.be.icon(attr=ens['section info']).xpath).set(random.choice(self.drive_data['auth_map_order']))
        self.tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=self.tg.be.icon(attr=ens['section info']).xpath).set(random.choice(self.drive_data['auth_def_user']))
    
    def test_AuthenticationReportRefresh(self):
        self.reportRefreshTemp()
