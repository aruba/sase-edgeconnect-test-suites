from .report import TabReport

class ApplicationTrends(TabReport):
    """
    Load Application Trends from UI
    """
    def __init__(self):
        super(ApplicationTrends, self).__init__()
        self.el = self.be.el['gms_application_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],2)]
