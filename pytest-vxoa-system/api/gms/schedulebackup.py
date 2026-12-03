from .report import TabReport

class ScheduleBackup(TabReport):
    """
    Load Scheduled Backup dialog from UI
    """
    def __init__(self):
        super(ScheduleBackup, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'], self.be.el['gms_main_menu']['link ga_schedule_backup']]
        self.el = self.be.el['gms_schedule_backup']

