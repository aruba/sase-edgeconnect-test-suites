from .report import TabReport

class ChangeLogLevel(TabReport):
    def __init__(self):
        super(ChangeLogLevel, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_change_log_level']]
        self.el = self.be.el['gms_change_log_level']
