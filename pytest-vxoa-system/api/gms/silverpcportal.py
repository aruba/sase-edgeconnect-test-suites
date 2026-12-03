from .report import TabReport

class SilverpcPortal(TabReport):
    def __init__(self):
        super(SilverpcPortal, self).__init__()
        self.el = self.be.el['gms_silver_peak_cloud_portal']
        self.menu_nav = [self.be.el['gms_main_menu']['link gms_administration'],self.be.el['gms_main_menu']['link ga_silver_pc_portal']]
