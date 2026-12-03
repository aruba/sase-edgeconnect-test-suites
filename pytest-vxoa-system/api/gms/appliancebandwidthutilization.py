from .report import TabReport

class ApplianceBandwidthUtilization(TabReport):
    """
    Load Appliance Bandwidth Utilization from UI
    """
    def __init__(self):
        super(ApplianceBandwidthUtilization, self).__init__()
        self.el = self.be.el['gms_appliance_bandwidth_utilization']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_utilization'],1)]
