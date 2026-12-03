import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_export
]
class TestACLSTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = ACLSTab()
        self.file_name = 'aclsReport-%m-%d-%Y.csv'
        
    def config(self):
        el = self.tg.be.el['gms_template_acls']
        time.sleep(3)
        self.tg.be.button(ui_name=el['button add_rule']).click()
        self.tg.tb.set(value={el['table hdr_prio']:random.randint(1,65534), el['table hdr_permit']:'', el['table hdr_comment']:genRandomChar('alphabet', 8)})
        self.tg.be.radiobutton(ui_name=el['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
    
    def restore(self):
        self.tg.switchTempGroup(self.groupname)
        self.tg.tb.delete()
    
    def test_ACLSTabExport(self):
        self.reportExportTemp(True)
