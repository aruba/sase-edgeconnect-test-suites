from .report import TabReport

class ApplianceFlowCounts(TabReport):
    """
    Load Appliance flow counts from UI
    """
    def __init__(self):
        super(ApplianceFlowCounts, self).__init__()
        self.el = self.be.el['gms_appliance_flow_counts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_counts'],1)]
