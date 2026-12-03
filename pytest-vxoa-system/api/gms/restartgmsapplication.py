from .report import TabReport

class RestartGmsApp(TabReport):
    def __init__(self):
        super(RestartGmsApp, self).__init__()
        self.el = self.be.el['gms_restart_gms_app']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_restart_gms_app']]
