from .report import TabReport

class OverlayManagerSettings(TabReport):
    def __init__(self):
        super(OverlayManagerSettings, self).__init__()
        self.el = self.be.el['gms_overlay_manager_settings']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_overlay_manager_settings']]
