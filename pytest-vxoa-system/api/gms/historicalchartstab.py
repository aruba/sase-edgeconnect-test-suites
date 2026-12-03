from .report import TabReport

class HistoricalchartsTab(TabReport):
    """
    Load Historicalcharts tab from UI
    """
    def __init__(self):
        super(HistoricalchartsTab, self).__init__()
        self.el = self.be.el['gms_historical_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link support'],self.be.el['gms_main_menu']['link tabs_historical_charts']]
