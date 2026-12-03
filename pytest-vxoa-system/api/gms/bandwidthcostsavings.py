from .report import TabReport

class BandwidthCostSavings(TabReport):
    """
    Load Appliance Bandwidth Summary from UI
    """
    def __init__(self):
        super(BandwidthCostSavings, self).__init__()
        self.el = self.be.el['gms_bandwidth_cost_savings']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_cost_savings'],1)]
        self.tb2 = self.tb(table=self.el['text cost_con'])
