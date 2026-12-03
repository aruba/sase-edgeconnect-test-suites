from .report import TabReport

class ApplianceMaxBandwidth(TabReport):
    """
    Load Appliance Max Bandwidth from UI
    """
    def __init__(self):
        super(ApplianceMaxBandwidth, self).__init__()
        self.el = self.be.el['gms_appliance_max_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_max_bandwidth'],1)]
