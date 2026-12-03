from .report import TabReport

class DscpTrends(TabReport):
    """
    Load dscp trends from UI
    """
    def __init__(self):
        super(DscpTrends, self).__init__()
        self.el = self.be.el['gms_dscp_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],5)]
