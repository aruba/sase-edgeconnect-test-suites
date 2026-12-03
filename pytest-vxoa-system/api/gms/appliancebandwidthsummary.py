from .report import TabReport

class ApplianceBandwidthSummary(TabReport):
    """
    Load Appliance Bandwidth Summary from UI
    """
    def __init__(self):
        super(ApplianceBandwidthSummary, self).__init__()
        self.el = self.be.el['gms_appliance_bandwidth_summary']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],2)]
