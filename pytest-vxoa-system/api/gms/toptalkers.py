from .report import TabReport

class TopTalkers(TabReport):
    """
    Load Application Trends from UI
    """
    def __init__(self):
        super(TopTalkers, self).__init__()
        self.el = self.be.el['gms_top_talkers']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_top_talker']]
