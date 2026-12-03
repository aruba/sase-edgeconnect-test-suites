from .report import TabReport

class ApplyOverlays(TabReport):
    def __init__(self):
        super(ApplyOverlays, self).__init__()
        self.el = self.be.el['gms_apply_overlays']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_apply_overlays']]
