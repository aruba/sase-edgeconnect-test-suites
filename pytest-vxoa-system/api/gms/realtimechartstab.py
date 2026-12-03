from .report import TabReport

class RealtimechartsTab(TabReport):
    """
    Load Realtimecharts tab from UI
    """
    def __init__(self):
        super(RealtimechartsTab, self).__init__()
        self.el = self.be.el['gms_realtime_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link support'],self.be.el['gms_main_menu']['link tabs_realtime_charts']]
