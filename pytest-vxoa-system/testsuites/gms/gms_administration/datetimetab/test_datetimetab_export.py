import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_export
]
class TestDateTimeTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = DateTimeTab()
        self.file_name = 'dateTimeReport-%m-%d-%Y.csv'
        
    def config(self):
        self.el = self.tg.be.el['gms_templates_datetime']
        timezones = self.tg.be.select(ui_name=self.el['select timezone'], ignore_hidden=True).options
        self.tg.be.select(ui_name=self.el['select timezone'], ignore_hidden=True).set(random.choice(timezones))
        self.tg.be.radiobutton(ui_name=self.el['radiobutton ntp'], ignore_hidden=True).set()
        for ip in genIpAddr(qty=3):
            self.tg.be.button(ui_name=self.el['button add'], ignore_hidden=True).click()
            self.tg.tb.set(value=[ip, ''])
        
    def restore(self):
        self.tg.be.select(ui_name=self.el['select timezone'], ignore_hidden=True).set('UTC')
        self.tg.be.radiobutton(ui_name=self.el['radiobutton ntp'], ignore_hidden=True).set()
        self.tg.tb.delete()
        self.tg.be.button(ui_name=self.el['button add'], ignore_hidden=True).click()
        self.tg.tb.set(value=[self.drive_data['ntp_server'][0],'4'])
        
    def test_DateTimeTabExport(self):
        self.reportExportTemp(config_req=True)
