from .report import TabReport

class ScheduleTZ(TabReport):
    """
    Class for schedule timezone.
    """
    def __init__(self):
        super(ScheduleTZ, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_schedule_tz']]
        self.el = self.be.el['gms_schedule_tz']
        
