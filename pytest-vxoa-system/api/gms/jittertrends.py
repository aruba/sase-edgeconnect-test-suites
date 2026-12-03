from .report import TabReport

class JitterTrends(TabReport):
    """
    Load jitter trends from UI
    """
    def __init__(self):
        super(JitterTrends, self).__init__()
        self.el = self.be.el['gms_jitter_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],8)]
