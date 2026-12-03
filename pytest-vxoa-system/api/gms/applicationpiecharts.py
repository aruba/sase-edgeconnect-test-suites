from .report import TabReport

class ApplicationPieCharts(TabReport):
    """
    Load Application Pie Charts from UI
    """
    def __init__(self):
        super(ApplicationPieCharts, self).__init__()
        self.el = self.be.el['gms_application_pie_charts']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_pie_charts'],1)]
