import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_export
]
class TestSNMPTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author:yizhang
    """
    def init(self):
        self.report = SNMPTab()
        self.file_name = 'snmpReport-%m-%d-%Y.csv'
    
    def config(self):
        self.el = self.tg.be.el['vxoa_admin_snmp']
        self.tg.be.checkbox(ui_name=self.el['checkbox enable_snmp'], ignore_hidden=True).set(True)
        self.tg.be.checkbox(ui_name=self.el['checkbox enable_snmp_traps'], ignore_hidden=True).set(random.choice([True, False]))
        self.tg.tr = self.tg.tb(table=self.tg.be.icon(attr='gridContainer').xpath)
        self.tg.tr.delete()
        for ip in genIpAddr(qty=3):
            self.tg.be.button(ui_name=self.el['button add'], section=self.tg.be.icon(attr='addContainer').xpath).click()
            self.tg.tr.set(value=[ip, None, '', random.choice([True, False])])
        
    def test_SNMPTabExport(self):
        self.reportExportTemp(config_req=True)
