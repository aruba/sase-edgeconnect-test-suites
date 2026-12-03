from .report import TabReport

class ShaperTrends(TabReport):
    """
    Load shaper trends from UI
    """
    def __init__(self):
        super(ShaperTrends, self).__init__()
        self.el = self.be.el['gms_shaper_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],6)]
