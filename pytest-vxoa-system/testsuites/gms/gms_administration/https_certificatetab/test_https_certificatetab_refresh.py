import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_https_certificatetab_refresh
]
class TestHTTPSCertificateTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    GMS-10344: Verify correct data will be displayed when clicking "Refresh" button.
    author: yizhang 
    """
    def init(self):
        self.report = HTTPSCertificateTab()
    
    def config(self):
        el = self.tg.be.el['gms_templates_https_certificate']
        self.tg.uploadHTTPSCertificate(self.drive_data["certs"])
        self.tg.be.button(ui_name=el['button add_dlg_add']).click()
        self.tg.waitWaitingDialogInvisiable()
    
    def after(self):
        time.sleep(120)
        self.step.genStep("Verify the content for View dialog is correct.")
        for n,app in enumerate([self.app1['name'].upper(), self.app2['name'].upper()]):
            sec = self.report.tb.select(row=app, column=self.report.el['table certificate'])['loc']
            self.report.be.text(ui_name='View', section=sec).click()
            ui_data = re.sub(r'\n\s*', '', self.report.be.icon(attr=self.report.el['icon view'], section=self.report.be.icon(attr=self.report.el['icon view'], ignore_hidden=True).xpath).text)
            rest_data = re.sub(r'\n\s*', '', applianceGet(self.report.rest, other_app='no' if n==0 else 'yes')['results'][10]['pretty'])
            self.report.be.icon(attr=self.report.be.el['common_element']['icon x_close'], section=self.report.el['text view_dlg_title']).click()
            self.step.genInfo("UI: %s, Rest: %s." % (ui_data, rest_data))
            assert_true(rest_data in ui_data)
        
    def test_HTTPSCertificateTabRefresh(self):
        self.reportRefreshTemp()
