from .report import TabReport

class ApplianceFlowTrends(TabReport):
    """
    Load Appliance flow trends from UI
    """
    def __init__(self):
        super(ApplianceFlowTrends, self).__init__()
        self.el = self.be.el['gms_appliance_flow_trends']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_bandwidth_trends'],4)]
