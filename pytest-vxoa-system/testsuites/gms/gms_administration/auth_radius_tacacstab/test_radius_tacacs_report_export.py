import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_export
]
class TestRadiusTacacsReportExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = AuthTab(False)
        self.file_name = 'radiusTacacsReport-%m-%d-%Y.csv'
        self.file_title = 'RADIUS/TACACS+ Report'
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click()
    
    def config(self):
        el = self.tg.be.el['gms_template_auth']
        ra_tb = self.tg.tb(table=el['text radius_server_title'], index=el['text radius_server_table_header_server'])
        ta_tb = self.tg.tb(table=el['text tacacs_server_title'], index=el['text tacacs_server_table_header_server'])
        for i in range(random.randint(1,3)):
            self.tg.be.button(ui_name=el['button radius_server_add'],section=self.tg.be.icon(attr=el['section radius']).xpath).click()
            ra_tb.set(value={el['text radius_server_table_header_server']:genIpAddr()[0], el['text radius_server_table_header_port']:random.randint(1,65535),
                             el['text radius_server_table_header_key']:genRandomChar(), el['text radius_server_table_header_timeout']:random.randint(1,15),
                             el['text radius_server_table_header_retries']:random.randint(0,3), el['text radius_server_table_header_enabled']:random.choice([True,False])})
            self.tg.be.button(ui_name=el['button tacacs_server_add'],section=self.tg.be.icon(attr=el['section tacacs']).xpath).click()
            ta_tb.set(value={el['text tacacs_server_table_header_server']:genIpAddr()[0], el['text tacacs_server_table_header_port']:random.randint(1,65535), 
                             el['text tacacs_server_table_header_key']:genRandomChar(), el['text tacacs_server_table_header_type']:'',
                             el['text tacacs_server_table_header_timeout']:random.randint(1,15), el['text tacacs_server_table_header_retries']:random.randint(0,3),
                             el['text tacacs_server_table_header_enabled']:random.choice([True,False])})
                    
    def test_RadiusTacacsReportExport(self):
        self.reportExportTemp(True)
