from .report import TabReport

class ApplicationBandwidth(TabReport):
    """
    Load Application Bandwidth Summary from UI
    """
    def __init__(self):
        super(ApplicationBandwidth, self).__init__()
        self.el = self.be.el['gms_application_bandwidth']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],(self.be.el['gms_main_menu']['link tabs_summary'],3)]
