from .report import TabReport

class BandwidthTrends(TabReport):
    """
    Load Appliance Bandwidth Summary from UI
    """
    def __init__(self):
        super(BandwidthTrends, self).__init__()
        self.el = self.be.el['gms_bandwidth_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],1)]
