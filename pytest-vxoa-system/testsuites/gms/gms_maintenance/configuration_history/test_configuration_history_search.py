import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_search
]
class TestConfigurationHistorySearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify the function 'Search' of Configuration History tab
    author: llei
    """ 
    
    def init(self):
        self.report = ConfigurationHistoryTab()
        self.search_column = self.report.el['table host_name']
        self.search_area = self.report.be.icon(attr=self.report.el['icon app_cfg_dlg'],attr_partial=False).xpath
        
    def before(self):
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close']).click()
        
        self.step.genStep('Backup appliance in Maintenance-->Backup Now.')
        self.ba = BackupApp()
        self.ba.openBackupDlg()
        comment = self.ba.genBackupComment()
        self.ba.doBackupApp(comment)
        btn_close = self.ba.be.button(ui_name=self.ba.elb['button close'], section=self.ba.elb['section backup'])
        self.ba.waitBtnClickable(btn_close)
        btn_close.click()
        
        self.step.genStep('Open the Configuration History dialog.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
    def after(self):
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        
    def test_configurationHistorySearch(self):
        self.reportSearchTemp(config_req=False)
        
