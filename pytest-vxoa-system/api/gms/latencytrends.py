from .report import TabReport

class LatencyTrends(TabReport):
    """
    Load latency trends from UI
    """
    def __init__(self):
        super(LatencyTrends, self).__init__()
        self.el = self.be.el['gms_latency_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],9)]
