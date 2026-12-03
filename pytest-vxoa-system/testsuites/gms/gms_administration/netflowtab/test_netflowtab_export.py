import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_export
]
class TestNetflowTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: rwei
    """
    def init(self):
        self.report = NetFlowTab()
        self.file_name = 'netFlowReport-%m-%d-%Y.csv'
        
    def config(self):
        self.el = self.tg.be.el['gms_template_netflow']
        self.tg.be.checkbox(ui_name=self.el['checkbox flow_exp_en'], ignore_hidden=True).set(True)
        self.tg.be.inputbox(ui_name=self.el['inputbox active_flow_timeout'], ignore_hidden=True).set(random.randint(1,30))
        self.tg.be.checkbox(ui_name=self.el['checkbox wan_tx'], num=1, ignore_hidden=True).set(True)
        self.tg.be.checkbox(ui_name=self.el['checkbox wan_rx'], num=2, ignore_hidden=True).set(True)
        self.tg.be.checkbox(ui_name=self.el['checkbox lan_tx'], num=3, ignore_hidden=True).set(True)
        self.tg.be.checkbox(ui_name=self.el['checkbox lan_rx'], num=4, ignore_hidden=True).set(True)
        for ip in genIpAddr(qty=2):
            self.tg.be.button(ui_name=self.el['button add'], ignore_hidden=True).click()
            self.tg.tb.set(value=[None, ip, random.randint(1, 65535)])
    
    def test_NetflowTabExport(self):
        self.reportExportTemp(config_req=True)
