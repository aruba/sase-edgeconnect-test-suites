from .report import TabReport

class BackupNowGMSTab(TabReport):
    def __init__(self):
        super(BackupNowGMSTab, self).__init__()
        self.el = self.be.el['gms_admin_backup']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_backupnow']]
        
