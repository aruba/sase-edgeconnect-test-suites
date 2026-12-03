from .report import TabReport

class ScheduleRS(TabReport):
    """
    Load Scheduled Reboot/Shutdown dialog from UI
    """
    def __init__(self):
        super(ScheduleRS, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'], self.be.el['gms_main_menu']['link mtn_scheduled_srs']]
        self.el = self.be.el['gms_schedule_reboot_shutdown']
        self.tb = self.tb(table=self.el['text def_dialog_title'])

