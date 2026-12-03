from .report import TabReport

class DscpPieCharts(TabReport):
    """
    Load dscp pie charts from UI
    """
    def __init__(self):
        super(DscpPieCharts, self).__init__()
        self.el = self.be.el['gms_dscp_pie_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_pie_charts'],3)]
