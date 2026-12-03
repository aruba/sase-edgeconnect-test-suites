from .report import TabReport

class TrafficClassPieCharts(TabReport):
    """
    Load traffic class pie charts from UI
    """
    def __init__(self):
        super(TrafficClassPieCharts, self).__init__()
        self.el = self.be.el['gms_traffic_class_pie_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_pie_charts'],4)]
