from .report import TabReport

class LossTrends(TabReport):
    """
    Load loss trends from UI
    """
    def __init__(self):
        super(LossTrends, self).__init__()
        self.el = self.be.el['gms_loss_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],7)]
