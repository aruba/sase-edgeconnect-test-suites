import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_selecting_different_appliances
]
class TestRadiusTacacsReportSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify "RADIUS and TACACS" view of 'Auth RADIUS TACACS' tab is displayed correctly when selecting different appliances.
    author: yizhang
    """
    def init(self):
        self.report = AuthTab(False)
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click()
    
    def config(self):
        el = self.tg.be.el['gms_template_auth']
        self.tg.be.button(ui_name=el['button radius_server_add'],section=self.tg.be.icon(attr=el['section radius']).xpath).click(1)
        ra_tb = self.tg.tb(table=el['text radius_server_title'], index=el['text radius_server_table_header_server'])
        ra_tb.set(value={el['text radius_server_table_header_server']:genIpAddr()[0], el['text radius_server_table_header_key']:genRandomChar()})
        self.tg.be.button(ui_name=el['button tacacs_server_add'],section=self.tg.be.icon(attr=el['section tacacs']).xpath).click(1)
        ta_tb = self.tg.tb(table=el['text tacacs_server_title'], index=el['text tacacs_server_table_header_server'])
        ta_tb.set(value={el['text tacacs_server_table_header_server']:genIpAddr()[0], el['text tacacs_server_table_header_key']:genRandomChar()})
                    
    def test_RadiusTacacsReportSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp(True)
